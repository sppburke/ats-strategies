"""Portable unit tests and host integration proof (HostFlow) for phase-isolated orchestration.

Portable tests run in `scripts/ci_local.sh --scope harness` and GitHub Actions without bwrap or /mnt/data.
Run the full host integration suite with:
    PHASE1_HOST_TEST=1 PYTHONPATH=src:tests python3 -B -m unittest -v test_phase1_orchestration.HostFlow
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import sqlite3
import stat
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from harness import data, fleet_sim, lucid_bridge, optimizer, registry, stats, studies, tbbo
from harness.instruments import load_calendar, load_instrument
import query_papers_ro
from test_fleet_exposure import DeploymentPricingCases
from test_tbbo import stage_synthetic_archive, use_synthetic_archive


def _synthetic_mnq_grid(dataset_id: str, seed: int = 1, n_days: int = 160,
                        start: str = "2020-05-01") -> data.BarGrid:
    """Synthetic MNQ BarGrid spanning two eras with finite bars through minute 1380."""
    rng = np.random.default_rng(seed)
    dates = pd.bdate_range(start, periods=n_days).strftime("%Y-%m-%d").tolist()
    days = np.array(dates, dtype="datetime64[D]").astype(np.int64)
    O = np.full((n_days, 1381), np.nan)
    H = np.full((n_days, 1381), np.nan)
    L = np.full((n_days, 1381), np.nan)
    C = np.full((n_days, 1381), np.nan)
    V = np.full((n_days, 1381), np.nan)
    px = 18000.0
    for d in range(n_days):
        base = px + rng.normal(0, 15.0)
        base = round(base / 0.25) * 0.25
        # Populate key intraday minutes + continuous 930..1380 for clean bracket walks & exits.
        for m in (1, 61, *range(930, 1381)):
            step = round(float(rng.normal(0.0, 2.0)) / 0.25) * 0.25
            o = base
            c = o + step
            hi = max(o, c) + 1.5
            lo = min(o, c) - 1.5
            O[d, m], H[d, m], L[d, m], C[d, m], V[d, m] = o, hi, lo, c, 100.0
            base = c
        px = base
    end = np.full(n_days, 1380, dtype=np.int64)
    ref = np.full(n_days, 61, dtype=np.int64)
    short = np.zeros(n_days, dtype=bool)
    return data.BarGrid(days, dates, O, H, L, C, V, ref, end, short, dataset_id=dataset_id,
                        cutoff_utc=data.RESEARCH[1], symbol="MNQ")


def _simple_causal_strategy(grid: data.BarGrid, instrument, params: dict) -> np.ndarray:
    """Strictly causal synthetic MNQ strategy with positive whole-tick stop & exit_m <= 1365."""
    dec_m = int(params.get("dec_m", 970))
    stop_t = int(params.get("stop_ticks", 40))
    tgt_t = int(params.get("target_ticks", 80))
    exit_m = int(params.get("exit_m", 1365))
    events = []
    for d in range(25, len(grid.days)):
        limit = min(int(grid.session_end[d]), exit_m)
        if dec_m >= limit:
            continue
        c = grid.C[d, dec_m]
        o = grid.O[d, 931]
        if not (np.isfinite(c) and np.isfinite(o)):
            continue
        side = 1 if c >= o else -1
        events.append((d, dec_m, 1, side, stop_t, tgt_t, limit))
    return np.asarray(events, dtype=np.int64).reshape(-1, 7)


class Phase1PortableTests(unittest.TestCase):
    def setUp(self):
        use_synthetic_archive(self)

    def test_dual_book_payout_boundary_4600_vs_4596_and_cash_conservation(self):
        # Confirmed cash reaches $4,600 while modeled profit reaches $4,596 (4 micros * $1 fee gap).
        # Buffer = $2,100, reserve = $2,000 -> confirmed allows $500, dual-book min($4,600, $4,596) allows $496 (< $500 -> $0).
        days = 2
        O = np.full((days, 1381), np.nan)
        H = np.full((days, 1381), np.nan)
        L = np.full((days, 1381), np.nan)
        C = np.full((days, 1381), np.nan)
        for d in range(days):
            for m in (944, 945, 946, 1365, 1380):
                O[d, m] = H[d, m] = L[d, m] = C[d, m] = 10000.0
        end = np.full(days, 1380, dtype=np.int64)
        A = np.full(days, 400.0)
        # Single event on day 0: stop_pts = 50 ($100 risk/micro); locked floor=100 uses f_risk2=0.10 on room=$4,100 -> floor(410/100) = 4 micros.
        E = np.array([[0, 944, 2, 1, 200, 1000, 1365]], dtype=np.float64)
        eo = np.array([0, 1, 1], dtype=np.int64)
        # Construct funded paths directly: stop_pts = 50.0, exit_bar = 946, raw_pts_per_micro = 50.5 -> gross = $101/micro.
        # On 4 micros: confirmed net = 4*(101 - 1) = +$400, modeled net = 4*(101 - 2) = +$396.
        # Start funded state at cash=4200, floor=100 (locked): cash ends at 4600, model ends at 4596!
        P = np.array([[50.0, 946.0, 50.5, 2.0, 10000.0, 10050.5]], dtype=np.float64)
        start_state = fleet_sim._Account(cash=4200.0, floor=100.0, cycle_start=3000.0, best=400.0, paid=0, qualifying=0)
        pol_legacy = fleet_sim.FleetPolicy(
            reserves_5=lucid_bridge.UNMODIFIED_V9_RESERVES,
            real_rt_fee=1.0,
            internal_cost_per_micro=2.0,
            dual_book_payout_check=False,
        )
        pol_dual = pol_legacy._replace(dual_book_payout_check=True)

        st_leg, net_leg, amt_leg, _, _, _ = fleet_sim._funded_day(0, eo, E, P, start_state, pol_legacy)
        st_dual, net_dual, amt_dual, _, _, _ = fleet_sim._funded_day(0, eo, E, P, start_state, pol_dual)

        self.assertAlmostEqual(net_leg, 400.0)
        self.assertAlmostEqual(net_dual, 400.0)
        self.assertAlmostEqual(amt_leg, 500.0)
        self.assertAlmostEqual(st_leg.cash, 4100.0)  # 4200 + 400 - 500
        self.assertAlmostEqual(amt_dual, 0.0)        # min(4600, 4596) - 2100 - 2000 = 496 < 500 -> blocked!
        self.assertAlmostEqual(st_dual.cash, 4600.0)

    def test_generic_exit_cutoff_1365_and_positive_stop_enforced(self):
        grid = _synthetic_mnq_grid("unadj_dev", seed=2, n_days=40)
        # exit_m == 0 must be rejected (would default to 16:00 CT in optimizer.py)
        with self.assertRaises(ValueError):
            lucid_bridge.validate_generic_events(np.array([[30, 970, 1, 1, 40, 80, 0]]), grid)
        # exit_m == 1366 (> 15:45 CT) must be rejected
        with self.assertRaises(ValueError):
            lucid_bridge.validate_generic_events(np.array([[30, 970, 1, 1, 40, 80, 1366]]), grid)
        with self.assertRaises(ValueError):
            lucid_bridge.validate_generic_events(np.array([[30, 970, 1, 1, 0, 80, 1365]]), grid)
        # Missing bar at scheduled exit cutoff 1365 must raise (no rollover past 1365)
        grid_gap = _synthetic_mnq_grid("unadj_dev", seed=2, n_days=40)
        grid_gap.O[30, 1365] = grid_gap.H[30, 1365] = grid_gap.L[30, 1365] = grid_gap.C[30, 1365] = np.nan
        ev = np.array([[30, 970, 1, 1, 4000, 8000, 1365]], dtype=np.int64)
        A = np.full(len(grid_gap.days), 400.0)
        eo, E, inc_flag, s_names = lucid_bridge.build_phase1_tape(grid_gap, A, ev, mode="standalone")
        with self.assertRaises(ValueError):
            lucid_bridge.price_phase1_tape(grid_gap, A, eo, E, inc_flag, s_names,
                                           lucid_bridge.SCENARIOS["base"], warmup_end_date="2020-05-01")

    def test_registry_dedup_closed_families_crash_recovery_and_holdout(self):
        with tempfile.TemporaryDirectory() as td:
            reg_path = Path(td) / "phase1_lucid_mnq.jsonl"
            pack_ledger_path = Path(td) / "pack_trials.jsonl"
            reg = registry.Phase1Registry(reg_path)
            gen = reg.init()
            self.assertEqual(gen["initial_study_s"], 4)
            self.assertEqual(gen["prior_trials_total"], 113_231)

            for closed in ("vorb_vbreak2_inner_micro_tweaks", "account_setting_grids",
                           "r173_rejected_mnq_rules", "v1_q2_stuck_relaxation",
                           "spd011_passive_breakout_limits", "phase1_cross_instrument_es_rty"):
                with self.assertRaises(ValueError):
                    reg.reserve("new_mech", {"k": 1}, pack_id="p1", dataset_hashes={"u": "abc"},
                                code_version="a" * 40, delta_min=500, max_ruin_prob=0.05, max_outlay=4000,
                                family_tag=closed)

            with self.assertRaises(ValueError):
                reg.reserve("mech_a", {"k": 1}, pack_id="p1", dataset_hashes={"u": "abc"},
                            code_version="a" * 40 + "+uncommitted", delta_min=500, max_ruin_prob=0.05, max_outlay=4000)

            # Atomic reservation assigns s=4, alpha_4=0.005, min_B=1000
            r1 = reg.reserve("Mech A", {"stop": 40}, pack_id="pack_slot5", dataset_hashes={"u": "abc"},
                             code_version="a" * 40, delta_min=500, max_ruin_prob=0.05, max_outlay=4000,
                             pack_ledger_path=pack_ledger_path)
            self.assertEqual(r1["study_s"], 4)
            self.assertAlmostEqual(r1["alpha_s"], 0.10 / 20)
            self.assertEqual(r1["min_B"], 1000)

            # Cross-worker duplicate (mechanism_key, params_hash) rejected even on different pack/slot!
            with self.assertRaises(ValueError):
                reg.reserve("  mech   a ", {"stop": 40}, pack_id="pack_slot6", dataset_hashes={"u": "abc"},
                            code_version="a" * 40, delta_min=500, max_ruin_prob=0.05, max_outlay=4000)

            # Simulate crash leaving open PRE_REGISTERED pack trial + open host reservation
            tl = stats.TrialLedger(path=pack_ledger_path)
            tl.seed_prior_trials(prior_trials=registry.PRIOR_MNQ_TRIALS)
            tid = tl.preregister("s4", "arm1", {"stop": 40}, "u", "a" * 40)
            reg.bind_trials(r1["reservation_id"], pack_ledger_path, [tid])
            rec = reg.reconcile_abandoned()
            self.assertEqual(rec["count"], 1)
            self.assertEqual(rec["reconciled"][0]["closed_pack_trials"], [tid])
            # Verify 0 open pack trials and n_trials incremented by failed trial
            rows = [json.loads(ln) for ln in pack_ledger_path.read_text().splitlines() if ln.strip()]
            opened = {r["trial_id"] for r in rows if r.get("status") == "PRE_REGISTERED"}
            closed = {r["trial_id"] for r in rows if r.get("status") in ("COMPLETED", "FAILED")}
            self.assertEqual(opened - closed, set())
            self.assertEqual(rows[-1]["n_trials"], 113_232)
            self.assertEqual(reg.status()["open_reservations"], [])
            self.assertEqual(reg.status()["next_s"], 5)
            # Single-use holdout unlock requires owner token + committed SHA + Gate A/B/C PASS
            with self.assertRaises(ValueError):
                reg.unlock_holdout(owner_approval_token="approved-by-sean-2026-12-23",
                                   candidate_sha="b" * 40, pack_id="pack_slot5",
                                   parity_receipts={"gate_a": "PASS", "gate_b": "BLOCKED", "gate_c": "PASS"})
            reg.unlock_holdout(owner_approval_token="approved-by-sean-2026-12-23",
                               candidate_sha="b" * 40, pack_id="pack_slot5",
                               parity_receipts={"gate_a": "PASS", "gate_b": "PASS", "gate_c": "PASS"})
            with self.assertRaises(ValueError):
                reg.unlock_holdout(owner_approval_token="approved-by-sean-2026-12-23",
                                   candidate_sha="b" * 40, pack_id="pack_slot5",
                                   parity_receipts={"gate_a": "PASS", "gate_b": "PASS", "gate_c": "PASS"})

    def test_lucid_bridge_causality_provenance_standalone_composite_and_b_enforcement(self):
        primary = _synthetic_mnq_grid("unadj_dev", seed=10, n_days=150, start="2020-05-01")
        secondary = _synthetic_mnq_grid("nt_backadj", seed=11, n_days=150, start="2020-05-01")
        mnq = load_instrument("MNQ")
        eras = {
            "era_1": (primary.dates[30], primary.dates[85]),
            "era_2": (primary.dates[86], primary.dates[-1]),
        }

        def peeking(grid, inst, params):
            ev = _simple_causal_strategy(grid, inst, params)
            for i in range(len(ev)):
                d = int(ev[i, 0])
                if d + 1 < len(grid.days) and np.isfinite(grid.C[d + 1, 970]):
                    ev[i, 3] = 1 if grid.C[d + 1, 970] > grid.O[d, 931] else -1
            return ev

        with self.assertRaises(AssertionError):
            lucid_bridge.verify_causality_suite(primary, mnq, peeking, {"dec_m": 970})

        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            phys = tdp / "execution_physics.json"
            src_d = tdp / "empty.json"
            src_d.write_text(json.dumps({"sessions": []}))
            tbbo.write_execution_physics(src_d, phys)

            # Enforce B >= min_bootstrap_for_study(s) when allow_small_b_synthetic=False
            with self.assertRaises(ValueError):
                lucid_bridge.run_phase1_lucid_study(
                    "s4_bcheck", primary, _simple_causal_strategy,
                    {"a1": {"stop_ticks": 40}, "a2": {"stop_ticks": 60}}, ["a1", "a2"],
                    study_s=10, eras=eras, warmup_end_date=primary.dates[25],
                    ledger_path=tdp / "l0.jsonl", delta_min=500, max_ruin_prob=0.10, max_outlay=5000,
                    secondary_grid=secondary, B=1000, horizon=30, blocks=(5, 10),
                    git_sha="c" * 40, physics_path=phys,
                )

            with self.assertRaises(ValueError):
                lucid_bridge.run_phase1_lucid_study(
                    "s4_shacheck", primary, _simple_causal_strategy,
                    {"a1": {"stop_ticks": 40}}, ["a1"],
                    study_s=4, eras=eras, warmup_end_date=primary.dates[25],
                    ledger_path=tdp / "l1.jsonl", delta_min=500, max_ruin_prob=0.10, max_outlay=5000,
                    secondary_grid=secondary, B=8, horizon=30, blocks=(5, 10),
                    git_sha="c" * 40 + "+uncommitted", physics_path=phys, allow_small_b_synthetic=True,
                )

            for mode in ("standalone", "composite"):
                rep = tdp / f"report_{mode}.md"
                res = lucid_bridge.run_phase1_lucid_study(
                    f"s4_{mode}", primary, _simple_causal_strategy,
                    {"a1": {"stop_ticks": 40, "target_ticks": 80}, "a2": {"stop_ticks": 60, "target_ticks": 120}},
                    ["a1", "a2"],
                    study_s=4, eras=eras, warmup_end_date=primary.dates[25],
                    ledger_path=tdp / f"ledger_{mode}.jsonl", delta_min=500, max_ruin_prob=0.10, max_outlay=5000,
                    mode=mode, secondary_grid=secondary, B=8, horizon=30, blocks=(5, 10),
                    git_sha="d" * 40, physics_path=phys, allow_small_b_synthetic=True, report_out=rep,
                )
                self.assertEqual(res["git_sha"], "d" * 40)
                self.assertEqual(res["execution_physics_status"], "UNCALIBRATED")
                self.assertTrue(res["dual_book_payout_check"])
                self.assertEqual(res["reserves_5"], [2000.0] * 5)
                self.assertIn(res["verdict"], (stats.KEEP, stats.INSUFFICIENT, stats.CHANGE))
                m1_rows = [r for r in res["rows"] if r["series"] == "primary" and r["scenario"] == "measured_1"]
                self.assertTrue(m1_rows)
                self.assertEqual({r["L"] for r in m1_rows}, {5})
                rep_txt = rep.read_text()
                self.assertTrue(rep.is_file() and "Net/Day" in rep_txt)
                self.assertIn("Measured Archive Slippage Summary (`measured_1`", rep_txt)
                self.assertIn("VBreak2 intraday proxy", rep_txt)
                if mode == "composite":
                    self.assertIn("a1", res["composite_overlap"])

    def test_execution_physics_29_to_30_dedup_and_forbidden_keys(self):
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            def make_drift(n_signals: int) -> Path:
                sessions = []
                for i in range(n_signals):
                    d_str = (pd.Timestamp("2026-12-28") + pd.Timedelta(days=i)).strftime("%Y-%m-%d")
                    tr = {
                        "status": "MATCHED", "settlement": "CONFIRMED",
                        "bot": "FastEval50K" if i % 2 == 0 else "FastFunded50K",
                        "build": "v48" if i % 4 == 0 else ("v49" if i % 2 == 0 else "v10"),
                        "slot": "VORB" if i < 15 else "VBreak2", "signalBar": "09:00" if i < 15 else "11:30",
                        "liveQty": 5 if i < 15 else 10,
                        "entryVsNextOpenTicks": 1.5, "exitSlipTicks": 0.5,
                        "liveExitReason": "FPX", "liveActualFeeUSD": 5.0 if i < 15 else 10.0,
                        "liveNetActualUSD": 250.0, "side": "LONG",
                        "entryDispatchMs": {"total": 4.2, "barToSub": 1.1},
                        "submitToFillMs": 450.0, "barCloseToFillMs": 530.0,
                        "clockOffsetMinMs": -25.0, "clockOffsetMaxMs": 20.0, "clockOffsetBoundMs": 25.0,
                    }
                    sessions.append({"alias": "lucid_e1", "tradingDate": d_str, "trades": [tr]})
                    if i == 0:
                        # Synchronized sibling account on identical signal -> counts ONCE, sums qty to 10!
                        sessions.append({"alias": "lucid_e2", "tradingDate": d_str, "trades": [dict(tr)]})
                p = tdp / f"drift_{n_signals}.json"
                p.write_text(json.dumps({"sessions": sessions}))
                return p

            out29 = tdp / "phys29.json"
            doc29 = tbbo.write_execution_physics(make_drift(29), out29)
            self.assertEqual(doc29["v48_distinct_trades"], 0)
            self.assertEqual(doc29["status"], "UNCALIBRATED")
            self.assertEqual(doc29["latency_ms"], {})
            self.assertEqual(doc29["size_strata"]["6-19"]["total_contracts"], 0)
            read29 = tbbo.read_execution_physics(out29)
            self.assertEqual(read29["status"], "UNCALIBRATED")

            out30 = tdp / "phys30.json"
            doc30 = tbbo.write_execution_physics(make_drift(30), out30)
            self.assertEqual(doc30["v48_distinct_trades"], 30)
            self.assertEqual(doc30["status"], "CALIBRATED")
            self.assertEqual(set(doc30["leg_slippage_ticks"].keys()), {"entry", "exit"})
            self.assertNotIn("barLag", doc30["latency_ms"].get("entry_dispatch", {}))
            self.assertEqual(doc30["size_strata"]["6-19"]["total_contracts"], 160)

            # Tampered physics file with outcome key or split exit key must be refused!
            bad = tdp / "bad_phys.json"
            bad_doc = dict(doc30, live_pnl_usd=100.0)
            bad.write_text(json.dumps(bad_doc))
            with self.assertRaises(ValueError):
                tbbo.read_execution_physics(bad)

    def test_extract_nt_backadj_dev_filters_and_enforces_cutoff(self):
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            src = tdp / "MNQ_m1.parquet"
            out = tdp / "mnq_nt_backadj_dev.parquet"
            manifest = tdp / "MANIFEST.sha256"
            rows = []
            for ts in ("2026-07-30 09:30:00", "2026-07-31 15:59:00", "2026-08-03 09:30:00"):
                rows.append({"time": pd.Timestamp(ts), "open": 20000.0, "high": 20005.0,
                             "low": 19995.0, "close": 20002.0, "volume": 100.0})
            pd.DataFrame(rows).to_parquet(src, index=False)
            info = data.extract_nt_backadj_dev(src, out, manifest_path=manifest)
            self.assertEqual(info["rows"], 2)
            self.assertEqual(info["last_date"], "2026-07-31")
            self.assertIn(info["sha256"], manifest.read_text())
            g = data.load_nt_backadj("research", path=out)
            self.assertEqual(g.dates, ["2026-07-30", "2026-07-31"])
            # Tampering dev file with post-cutoff bar raises QuarantineError when loaded as NT_BACKADJ_DEV
            with mock.patch.object(data, "NT_BACKADJ_DEV", src):
                with self.assertRaises(data.QuarantineError):
                    data.load_nt_backadj("research")

    def test_zero_target_trades_outlay_sign_and_incumbent_reserve_invariants(self):
        grid = _synthetic_mnq_grid("unadj_dev", seed=21, n_days=40)
        # Flat rising bars on day 30 from 970..1365 so a zero-target trade holds cleanly to cutoff 1365 (reason=3), NOT entry!
        for m in range(970, 1366):
            px = 20000.0 + (m - 970) * 0.25
            grid.O[30, m], grid.H[30, m], grid.L[30, m], grid.C[30, m] = px, px + 0.5, px - 0.5, px + 0.25
        ev_zero_tg = np.array([[30, 970, 1, 1, 200, 0, 1365]], dtype=np.int64)
        A = np.full(len(grid.days), 400.0)
        eo, E, inc_flag, s_names = lucid_bridge.build_phase1_tape(grid, A, ev_zero_tg, mode="standalone")
        P, ev_out, _ = lucid_bridge.price_phase1_tape(
            grid, A, eo, E, inc_flag, s_names, lucid_bridge.SCENARIOS["base"], warmup_end_date="2020-05-01"
        )
        # Funded path must NOT exit immediately at entry (bar 971) — must hold to cutoff 1365 with positive points!
        self.assertGreater(P[0, 0], 0.0)
        self.assertEqual(int(P[0, 1]), 1365)
        self.assertEqual(int(P[0, 3]), 3)
        self.assertGreater(P[0, 2], 50.0)
        # Eval path must also take the trade and make positive progress (not silently skipped on tg == 0!)
        self.assertGreater(ev_out.first[30, 0], 0.0)

        # Outlay check: _simulate_fleet_matrix computes opening_wallet - min_wallet (NOT raw min_wallet!)
        pol = lucid_bridge.lucid_phase1_policy()
        fake_out = np.zeros((4, 18), dtype=np.float64)
        fake_out[:, 0] = 5000.0
        fake_out[:, 7] = pol.opening_wallet - np.array([100.0, 200.0, 300.0, 400.0])  # min_wallet -> outlay 100..400
        with mock.patch.object(lucid_bridge, "simulate_fleet_batch", return_value=fake_out):
            _, row = lucid_bridge._simulate_fleet_matrix(
                np.zeros((1, 4, 10), dtype=np.int64), A, eo, E, P, ev_out, pol
            )
        self.assertAlmostEqual(row["worst5_outlay"], 400.0)

        # Incumbent reserves remain UNMODIFIED_V9_RESERVES even when candidate uses P5_DRAIN_RESERVES
        seen_inc_reserves = []
        orig_sim = lucid_bridge._simulate_fleet_matrix

        def spy_sim(years, A_, eo_, E_, P_, ev_, pol_):
            if pol_.reserves_5.tolist() == lucid_bridge.UNMODIFIED_V9_RESERVES.tolist():
                seen_inc_reserves.append(pol_.reserves_5.tolist())
            return orig_sim(years, A_, eo_, E_, P_, ev_, pol_)

        primary = _synthetic_mnq_grid("unadj_dev", seed=22, n_days=120, start="2020-05-01")
        eras = {"e1": (primary.dates[30], primary.dates[70]), "e2": (primary.dates[71], primary.dates[-1])}
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            phys = tdp / "phys.json"
            src_d = tdp / "empty.json"
            src_d.write_text(json.dumps({"sessions": []}))
            tbbo.write_execution_physics(src_d, phys)
            with mock.patch.object(lucid_bridge, "_simulate_fleet_matrix", side_effect=spy_sim):
                res = lucid_bridge.run_phase1_lucid_study(
                    "s4_p5drain", primary, _simple_causal_strategy,
                    {"a1": {"stop_ticks": 40, "target_ticks": 80}, "a2": {"stop_ticks": 60, "target_ticks": 120}},
                    ["a1", "a2"], study_s=4, eras=eras, warmup_end_date=primary.dates[25],
                    ledger_path=tdp / "l.jsonl", delta_min=500, max_ruin_prob=0.10, max_outlay=5000,
                    reserves_5=lucid_bridge.P5_DRAIN_RESERVES, B=4, horizon=20, blocks=(5,),
                    git_sha="e" * 40, physics_path=phys, allow_small_b_synthetic=True,
                )
        self.assertGreater(len(seen_inc_reserves), 0)
        self.assertEqual(res["reserves_5"], lucid_bridge.P5_DRAIN_RESERVES.tolist())

    def test_provenance_study_s_physics_floor_and_live_pid_reconcile(self):
        # 1. Host HARNESS_CODE_VERSION rejects conflicting caller git_sha
        with mock.patch.dict(os.environ, {"HARNESS_CODE_VERSION": "a" * 40}):
            self.assertEqual(optimizer.resolve_code_version("a" * 40), "a" * 40)
            with self.assertRaises(ValueError):
                optimizer.resolve_code_version("b" * 40)

        # 2. Incomplete partial physics document is rejected by closed schema, while tampered min_required=1
        # on a valid closed-schema document cannot bypass the 30-signal calibration floor.
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            partial_bad = tdp / "partial_bad_phys.json"
            partial_bad.write_text(json.dumps({
                "schema_version": tbbo.PHYSICS_SCHEMA,
                "status": "CALIBRATED",
                "v48_distinct_trades": 2,
                "min_required": 1,
                "slip_entry_ticks": {"n": 2, "p50": 0.5, "p90": 1.0, "mean": 0.5},
            }))
            with self.assertRaises(ValueError):
                tbbo.read_execution_physics(partial_bad)

            tampered = tdp / "tampered_phys.json"
            tampered_doc = tbbo._canonical_empty_physics(min_required=1, min_slot_required=1, min_bucket_required=1)
            tampered.write_text(json.dumps(tampered_doc))
            with self.assertRaises(ValueError):
                tbbo.read_execution_physics(tampered)

            valid_empty = tdp / "valid_empty_phys.json"
            valid_empty.write_text(json.dumps(tbbo._canonical_empty_physics()))
            doc = tbbo.read_execution_physics(valid_empty)
            self.assertEqual(doc["min_required"], 30)
            self.assertEqual(doc["min_slot_required"], 10)
            self.assertEqual(doc["min_bucket_required"], 10)
            self.assertEqual(doc["status"], "UNCALIBRATED")

            # 3. Host HARNESS_STUDY_S mismatch is rejected in run_phase1_lucid_study
            primary = _synthetic_mnq_grid("unadj_dev", seed=23, n_days=80, start="2020-05-01")
            eras = {"e1": (primary.dates[30], primary.dates[55]), "e2": (primary.dates[56], primary.dates[-1])}
            with mock.patch.dict(os.environ, {"HARNESS_STUDY_S": "7"}):
                with self.assertRaises(ValueError):
                    lucid_bridge.run_phase1_lucid_study(
                        "s_mismatch", primary, _simple_causal_strategy, {"a1": {"stop_ticks": 40}}, ["a1"],
                        study_s=4, eras=eras, warmup_end_date=primary.dates[25],
                        ledger_path=tdp / "lm.jsonl", delta_min=500, max_ruin_prob=0.10, max_outlay=5000,
                        B=4, horizon=20, blocks=(5,), git_sha="f" * 40, physics_path=valid_empty,
                        allow_small_b_synthetic=True,
                    )

            # 4. reconcile_abandoned spares live owner_pid and recovers dead owner_pid + its own pack ledger
            reg = registry.Phase1Registry(tdp / "reg.jsonl")
            reg.init()
            live_ledger = tdp / "live_pack.jsonl"
            dead_ledger = tdp / "dead_pack.jsonl"
            r_live = reg.reserve("live_mech", {"a": 1}, pack_id="p_live", dataset_hashes={"u": "1"},
                                 code_version="a" * 40, delta_min=500, max_ruin_prob=0.05, max_outlay=5000,
                                 pack_ledger_path=live_ledger, owner_pid=os.getpid())
            # Second concurrent reservation on the same pack_ledger_path (even via relative/unnormalized path) must be rejected
            with self.assertRaises(ValueError):
                reg.reserve("live_mech_2", {"a": 2}, pack_id="p_live", dataset_hashes={"u": "1"},
                            code_version="a" * 40, delta_min=500, max_ruin_prob=0.05, max_outlay=5000,
                            pack_ledger_path=str(live_ledger.parent / "." / live_ledger.name), owner_pid=os.getpid())
            # HARNESS_RESERVATION_ID threshold/open-state check in run_phase1_lucid_study
            with mock.patch.dict(os.environ, {"HARNESS_STATE": str(tdp), "HARNESS_RESERVATION_ID": r_live["reservation_id"]}):
                stage_synthetic_archive(tdp)
                reg_dir = tdp / "registry"
                reg_dir.mkdir(exist_ok=True)
                (reg_dir / "phase1_lucid_mnq.jsonl").write_text((tdp / "reg.jsonl").read_text())
                with self.assertRaisesRegex(ValueError, "disagree with open reservation"):
                    lucid_bridge.run_phase1_lucid_study(
                        "s_res_mismatch", primary, _simple_causal_strategy, {"a1": {"stop_ticks": 40}}, ["a1"],
                        study_s=r_live["study_s"], eras=eras, warmup_end_date=primary.dates[25],
                        ledger_path=tdp / "lres.jsonl", delta_min=999, max_ruin_prob=0.05, max_outlay=5000,
                        B=4, horizon=20, blocks=(5,), git_sha="f" * 40, physics_path=tampered,
                        allow_small_b_synthetic=True,
                    )
            r_dead = reg.reserve("dead_mech", {"b": 1}, pack_id="p_dead", dataset_hashes={"u": "1"},
                                 code_version="a" * 40, delta_min=500, max_ruin_prob=0.05, max_outlay=5000,
                                 pack_ledger_path=dead_ledger, owner_pid=999_999_999)
            tl_live = stats.TrialLedger(path=live_ledger)
            tl_live.seed_prior_trials({})
            tl_live.preregister("s4", "a1", {"a": 1}, "u", "a" * 40)
            tl_dead = stats.TrialLedger(path=dead_ledger)
            tl_dead.seed_prior_trials({})
            dead_tid = tl_dead.preregister("s5", "b1", {"b": 1}, "u", "a" * 40)

            rec = reg.reconcile_abandoned()
            self.assertEqual(rec["skipped_active"], [r_live["reservation_id"]])
            self.assertEqual(rec["count"], 1)
            self.assertEqual(rec["reconciled"][0]["reservation_id"], r_dead["reservation_id"])
            self.assertEqual(rec["reconciled"][0]["closed_pack_trials"], [dead_tid])
            self.assertIn(r_live["reservation_id"], reg.status()["open_reservations"])
            # Live pack ledger untouched (trial still PRE_REGISTERED)
            live_rows = [json.loads(ln) for ln in live_ledger.read_text().splitlines() if ln.strip()]
            self.assertEqual([r["status"] for r in live_rows], ["GENESIS", "PRE_REGISTERED"])

    def test_arm_policies_validation_reservation_digest_diagnostics_and_empty_composite(self):
        primary = _synthetic_mnq_grid("unadj_dev", seed=31, n_days=120, start="2020-05-01")
        secondary = _synthetic_mnq_grid("nt_backadj", seed=32, n_days=120, start="2020-05-01")
        eras = {
            "era_1": (primary.dates[30], primary.dates[70]),
            "era_2": (primary.dates[71], primary.dates[-1]),
        }
        empty_gen_calls = [0]

        def empty_policy_only_strategy(grid, inst, params):
            empty_gen_calls[0] += 1
            return np.empty((0, 7), dtype=np.int64)

        # 1. Validation: reject unknown keys, bools, unknown arm, baseline collisions, min_request > P1 cap ($2,000).
        base_pg = {"a1": {"k": 1}, "a2": {"k": 2}}
        for bad_pg, bad_ap in (
            ({"incumbent_v9": {"k": 1}}, None),
            ({"no_trade": {"k": 1}}, None),
            (base_pg, {"incumbent_v9": {"f_day_cap_p1": 600.0}}),
            (base_pg, {"missing_arm": {"f_day_cap_p1": 600.0}}),
            (base_pg, {"a1": {"n_slots": 10}}),
            (base_pg, {"a1": {"f_day_cap_p1": True}}),
            (base_pg, {"a1": {"min_request": 2100.0}}),
            (base_pg, {"a1": {"min_request": 400.0}}),
            (base_pg, {"a1": {"f_risk1": 0.0}}),
            (base_pg, {"a1": {"f_day_cap_repeat": -10.0}}),
        ):
            with self.subTest(bad_pg=bad_pg, bad_ap=bad_ap):
                with self.assertRaises(ValueError):
                    lucid_bridge.resolve_arm_policies(bad_pg, arm_policies=bad_ap)

        # Dual-book payout boundary remains preserved with customized f_risk1/f_risk2.
        A = np.full(2, 400.0)
        E = np.array([[0, 944, 2, 1, 200, 1000, 1365]], dtype=np.float64)
        eo = np.array([0, 1, 1], dtype=np.int64)
        P = np.array([[50.0, 946.0, 50.5, 2.0, 10000.0, 10050.5]], dtype=np.float64)
        st0 = fleet_sim._Account(cash=4200.0, floor=100.0, cycle_start=3000.0, best=400.0, paid=0, qualifying=0)
        pol_custom_dual = lucid_bridge.lucid_phase1_policy(f_risk1=0.05, f_risk2=0.10, f_day_cap_p1=0.0)
        st_out, _, amt_out, _, _, _ = fleet_sim._funded_day(0, eo, E, P, st0, pol_custom_dual)
        self.assertAlmostEqual(amt_out, 0.0)
        self.assertAlmostEqual(st_out.cash, 4600.0)

        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            stage_synthetic_archive(tdp)
            reg_dir = tdp / "registry"
            reg_dir.mkdir()
            reg = registry.Phase1Registry(reg_dir / "phase1_lucid_mnq.jsonl")
            reg.init()
            phys = tdp / "phys.json"
            src_d = tdp / "empty.json"
            src_d.write_text(json.dumps({"sessions": []}))
            tbbo.write_execution_physics(src_d, phys)

            param_grid = {"base_v9": {"cap": 300}, "p1_off_drain": {"cap": 0}}
            grid_layout = ["base_v9", "p1_off_drain"]
            precise_r2 = float(np.float32(0.12))
            arm_policies = {
                "base_v9": {},
                "p1_off_drain": {
                    "reserves_5": lucid_bridge.P5_DRAIN_RESERVES,
                    "min_request": -1.0,
                    "f_day_cap_p1": 0.0,
                    "f_day_cap_repeat": 300.0,
                    "f_risk1": 0.08,
                    "f_risk2": precise_r2,
                },
            }
            # Funded-policy studies must keep incumbent_descendant=True (seeding >= 113,231 prior trials).
            with self.assertRaisesRegex(ValueError, "incumbent_descendant=True"):
                lucid_bridge.run_phase1_lucid_study(
                    "s4_desc_fail", primary, empty_policy_only_strategy, param_grid, grid_layout,
                    study_s=4, eras=eras, warmup_end_date=primary.dates[25],
                    ledger_path=tdp / "l_desc.jsonl", delta_min=500, max_ruin_prob=0.10, max_outlay=5000,
                    mode="composite", secondary_grid=secondary, arm_policies=arm_policies,
                    incumbent_descendant=False, B=4, horizon=20, blocks=(5,), git_sha="a" * 40,
                    physics_path=phys, allow_small_b_synthetic=True,
                )
            canon_payload = lucid_bridge.build_policy_reservation_payload(
                param_grid, grid_layout, "composite", arm_policies=arm_policies, fixed={"family": "p1_cap"}
            )

            # 2a. Caller passes arm_policies, host reserved bare param_grid -> fails BEFORE strategy_fn & ledger.
            r_bare = reg.reserve(
                "bare_mech", param_grid, pack_id="p_bare", dataset_hashes={"u": "a"},
                code_version="a" * 40, delta_min=500, max_ruin_prob=0.10, max_outlay=5000,
            )
            empty_gen_calls[0] = 0
            l_bare = tdp / "l_bare.jsonl"
            with mock.patch.dict(os.environ, {"HARNESS_STATE": str(tdp), "HARNESS_RESERVATION_ID": r_bare["reservation_id"]}):
                with self.assertRaisesRegex(ValueError, "params_hash"):
                    lucid_bridge.run_phase1_lucid_study(
                        "s4_bare_fail", primary, empty_policy_only_strategy, param_grid, grid_layout,
                        study_s=r_bare["study_s"], eras=eras, warmup_end_date=primary.dates[25],
                        ledger_path=l_bare, delta_min=500, max_ruin_prob=0.10, max_outlay=5000,
                        mode="composite", secondary_grid=secondary, arm_policies=arm_policies,
                        B=4, horizon=20, blocks=(5,), git_sha="a" * 40, physics_path=phys,
                        allow_small_b_synthetic=True,
                    )
                self.assertEqual(empty_gen_calls[0], 0)
                self.assertFalse(l_bare.exists())

                # 2b. Caller passes non-default reserves_5 without arm_policies under bare reservation -> fails before scoring.
                with self.assertRaisesRegex(ValueError, "params_hash"):
                    lucid_bridge.run_phase1_lucid_study(
                        "s4_res5_fail", primary, empty_policy_only_strategy, param_grid, grid_layout,
                        study_s=r_bare["study_s"], eras=eras, warmup_end_date=primary.dates[25],
                        ledger_path=l_bare, delta_min=500, max_ruin_prob=0.10, max_outlay=5000,
                        mode="composite", secondary_grid=secondary, reserves_5=lucid_bridge.P5_DRAIN_RESERVES,
                        B=4, horizon=20, blocks=(5,), git_sha="a" * 40, physics_path=phys,
                        allow_small_b_synthetic=True,
                    )
                self.assertEqual(empty_gen_calls[0], 0)
                self.assertFalse(l_bare.exists())

                # 2c. Legacy unchanged-policy study succeeds under bare reservation.
                l_leg = tdp / "l_leg.jsonl"
                res_leg = lucid_bridge.run_phase1_lucid_study(
                    "s4_legacy_ok", primary, empty_policy_only_strategy, param_grid, grid_layout,
                    study_s=r_bare["study_s"], eras=eras, warmup_end_date=primary.dates[25],
                    ledger_path=l_leg, delta_min=500, max_ruin_prob=0.10, max_outlay=5000,
                    mode="composite", secondary_grid=secondary, B=4, horizon=20, blocks=(5,),
                    git_sha="a" * 40, physics_path=phys, allow_small_b_synthetic=True,
                )
                self.assertEqual(stats.TrialLedger(l_leg).verify_chain(), res_leg["ledger_head"])
            reg.complete(r_bare["reservation_id"], "KEEP", {})

            # 3. Host reserved canonical policy-bearing payload (with fixed):
            r_pol = reg.reserve(
                "policy_mech", canon_payload, pack_id="p_pol", dataset_hashes={"u": "a"},
                code_version="a" * 40, delta_min=500, max_ruin_prob=0.10, max_outlay=5000,
            )
            with mock.patch.dict(os.environ, {"HARNESS_STATE": str(tdp), "HARNESS_RESERVATION_ID": r_pol["reservation_id"]}):
                # 3a. Reverse omission: caller passes arm_policies=None & unmodified reserves -> fails before scoring!
                empty_gen_calls[0] = 0
                l_rev = tdp / "l_rev.jsonl"
                with self.assertRaisesRegex(ValueError, "params_hash"):
                    lucid_bridge.run_phase1_lucid_study(
                        "s5_rev_fail", primary, empty_policy_only_strategy, param_grid, grid_layout,
                        study_s=r_pol["study_s"], eras=eras, warmup_end_date=primary.dates[25],
                        ledger_path=l_rev, delta_min=500, max_ruin_prob=0.10, max_outlay=5000,
                        mode="composite", secondary_grid=secondary, B=4, horizon=20, blocks=(5,),
                        git_sha="a" * 40, physics_path=phys, allow_small_b_synthetic=True,
                    )
                self.assertEqual(empty_gen_calls[0], 0)
                self.assertFalse(l_rev.exists())

                # 3b. Tampered policy value -> fails before scoring!
                tampered_ap = {**arm_policies, "p1_off_drain": {**arm_policies["p1_off_drain"], "f_day_cap_p1": 600.0}}
                with self.assertRaisesRegex(ValueError, "params_hash"):
                    lucid_bridge.run_phase1_lucid_study(
                        "s5_tamper_fail", primary, empty_policy_only_strategy, param_grid, grid_layout,
                        study_s=r_pol["study_s"], eras=eras, warmup_end_date=primary.dates[25],
                        ledger_path=l_rev, delta_min=500, max_ruin_prob=0.10, max_outlay=5000,
                        mode="composite", secondary_grid=secondary, arm_policies=tampered_ap,
                        B=4, horizon=20, blocks=(5,), git_sha="a" * 40, physics_path=phys,
                        allow_small_b_synthetic=True,
                    )
                self.assertEqual(empty_gen_calls[0], 0)
                self.assertFalse(l_rev.exists())

                # 3c. Matching reservation succeeds; verify diagnostics, scoring, empty composite, report, and ledger!
                diag_policies: list[fleet_sim.FleetPolicy] = []
                sim_policies: list[fleet_sim.FleetPolicy] = []
                orig_diag = lucid_bridge._yearly_diagnostics
                orig_sim = lucid_bridge._simulate_fleet_matrix

                def spy_diag(grid, A_, eo_, E_, P_, ev_, pol_, mask):
                    diag_policies.append(pol_)
                    return orig_diag(grid, A_, eo_, E_, P_, ev_, pol_, mask)

                def spy_sim(years, A_, eo_, E_, P_, ev_, pol_):
                    sim_policies.append(pol_)
                    return orig_sim(years, A_, eo_, E_, P_, ev_, pol_)

                l_ok = tdp / "l_ok.jsonl"
                rep_ok = tdp / "rep_ok.md"
                with (
                    mock.patch.object(lucid_bridge, "_yearly_diagnostics", side_effect=spy_diag),
                    mock.patch.object(lucid_bridge, "_simulate_fleet_matrix", side_effect=spy_sim),
                ):
                    res_ok = lucid_bridge.run_phase1_lucid_study(
                        "s5_policy_ok", primary, empty_policy_only_strategy, param_grid, grid_layout,
                        study_s=r_pol["study_s"], eras=eras, warmup_end_date=primary.dates[25],
                        ledger_path=l_ok, delta_min=500, max_ruin_prob=0.10, max_outlay=5000,
                        mode="composite", secondary_grid=secondary, arm_policies=arm_policies,
                        B=4, horizon=20, blocks=(5, 10), git_sha="a" * 40, physics_path=phys,
                        allow_small_b_synthetic=True, report_out=rep_ok,
                    )

            # Empty generic composite yields 0 overlap and unmodified arm matches incumbent identically.
            for arm in param_grid:
                ov = res_ok["composite_overlap"][arm]
                self.assertEqual((ov["generic_trade_days"], ov["overlap_days"]), (0, 0))
                self.assertEqual((ov["overlap_frac_of_generic"], ov["jaccard_overlap"]), (0.0, 0.0))
            base_rows = [r for r in res_ok["rows"] if r["arm"] == "base_v9"]
            self.assertTrue(base_rows)
            for row in base_rows:
                self.assertAlmostEqual(row["delta_vs_inc"], 0.0, places=9)

            # Yearly diagnostics received exact resolved policy for incumbent_v9, base_v9, and p1_off_drain.
            self.assertEqual(len(diag_policies), 3)
            self.assertEqual((diag_policies[0].f_day_cap_p1, diag_policies[0].f_risk1), (300.0, 0.075))
            self.assertEqual((diag_policies[1].f_day_cap_p1, diag_policies[1].f_risk1), (300.0, 0.075))
            self.assertEqual((diag_policies[2].f_day_cap_p1, diag_policies[2].f_day_cap_repeat), (0.0, 300.0))
            self.assertEqual((diag_policies[2].f_risk1, diag_policies[2].f_risk2, diag_policies[2].min_request), (0.08, precise_r2, -1.0))
            self.assertEqual(diag_policies[2].reserves_5.tolist(), lucid_bridge.P5_DRAIN_RESERVES.tolist())
            # Scoring simulations saw customized policies on p1_off_drain and unmodified v9 on incumbent_v9.
            self.assertTrue(any(p.f_day_cap_p1 == 0.0 and p.f_risk2 == precise_r2 for p in sim_policies))
            self.assertEqual(res_ok["arm_policies"]["p1_off_drain"]["f_day_cap_p1"], 0.0)
            self.assertEqual(res_ok["arm_policies"]["p1_off_drain"]["min_request"], -1.0)
            rep_txt = rep_ok.read_text(encoding="utf-8")
            self.assertIn("## Effective Funded Policies", rep_txt)
            self.assertIn("`p1_off_drain`", rep_txt)
            self.assertIn("full-cap (-1)", rep_txt)
            self.assertIn("off (0)", rep_txt)
            self.assertIn(repr(precise_r2), rep_txt)

            # Trial ledger chain verifies cleanly with zero open registrations and records arm_policy.
            self.assertEqual(stats.TrialLedger(l_ok).verify_chain(), res_ok["ledger_head"])
            l_rows = [json.loads(ln) for ln in l_ok.read_text(encoding="utf-8").splitlines() if ln.strip()]
            opened = {r["trial_id"] for r in l_rows if r.get("status") == "PRE_REGISTERED"}
            closed = {r["trial_id"] for r in l_rows if r.get("status") in ("COMPLETED", "FAILED")}
            self.assertEqual(opened - closed, set())
            pre_by_arm = {r["hypothesis_id"]: r["params"] for r in l_rows if r.get("status") == "PRE_REGISTERED"}
            self.assertEqual(pre_by_arm["p1_off_drain"]["arm_policy"]["f_day_cap_p1"], 0.0)
            self.assertEqual(pre_by_arm["p1_off_drain"]["reserves_5"], lucid_bridge.P5_DRAIN_RESERVES.tolist())

    def test_decoupled_eval_mode_and_fleet_coordination_hooks(self):
        # Synthetic primary & secondary grids with positive drift so half_edge computes nonzero causal shifts.
        primary = _synthetic_mnq_grid("unadj_dev", seed=41, n_days=140, start="2020-05-01")
        secondary = _synthetic_mnq_grid("nt_backadj", seed=42, n_days=140, start="2020-05-01")
        for g in (primary, secondary):
            for d in range(len(g.days)):
                base = float(g.O[d, 930])
                for m in range(930, 1381):
                    px = base + (m - 930) * 0.25
                    g.O[d, m], g.H[d, m], g.L[d, m], g.C[d, m] = px, px + 1.5, px - 0.5, px + 0.25
        eras = {
            "era_1": (primary.dates[35], primary.dates[85]),
            "era_2": (primary.dates[86], primary.dates[-1]),
        }
        strat_calls = [0]

        def overlapping_codes_2_and_3_strategy(grid, inst, params):
            """Emit causal generic events using sleeve codes 2 and 3 overlapping VORB/VBreak2 windows."""
            strat_calls[0] += 1
            st = int(params.get("stop_ticks", 40))
            ev = []
            for d in range(25, len(grid.days)):
                if np.isfinite(grid.C[d, 940]):
                    ev.append((d, 940, 2, 1, st, 2 * st, 1080))
                if np.isfinite(grid.C[d, 1105]):
                    ev.append((d, 1105, 3, 1, st, 2 * st, 1280))
            return np.asarray(ev, dtype=np.int64).reshape(-1, 7)

        # 1. Legacy 6-key policy hash stays unchanged when no fleet-coord keys and eval_mode="same".
        pg = {"a1": {"stop_ticks": 40}, "a2": {"stop_ticks": 60}}
        gl = ["a1", "a2"]
        ap6 = {"a1": {"f_day_cap_p1": 600.0}, "a2": {"f_day_cap_p1": 900.0}}
        p6 = lucid_bridge.build_policy_reservation_payload(pg, gl, "composite", arm_policies=ap6)
        self.assertNotIn("eval_mode", p6)
        self.assertEqual(set(p6["arm_policies"]["a1"].keys()), lucid_bridge.FUNDED_POLICY_KEYS)
        self.assertEqual(
            registry.params_digest(p6),
            "6846d6c2d0e234f772ef186311a67d11d32e3a5dd0ec439ab5348a75195b6591",
        )

        # 2. Strict validation for all 7 fleet-coordination controls and eval_mode.
        for bad_cfg in (
            {"canary_gate": 1},
            {"canary_gate": "false"},
            {"stagger": True},
            {"stagger": 1.5},
            {"stagger": -1},
            {"rebuy_cooldown": -1},
            {"rebuy_cooldown": False},
            {"freeze_after_fails": 0},
            {"freeze_sessions": -2},
            {"stop_after_fails": 0},
            {"freeze_after_fails": 4, "stop_after_fails": 3},
            {"sync_law3_max_pause": -1},
        ):
            with self.subTest(bad_cfg=bad_cfg):
                with self.assertRaises(ValueError):
                    lucid_bridge.resolve_arm_policies(pg, arm_policies={"a1": bad_cfg})
        with self.assertRaises(ValueError):
            lucid_bridge.build_policy_reservation_payload(pg, gl, "composite", eval_mode="bogus")

        # 3. Direct tape pricing check: eval_mode="incumbent_v48" with overlapping generic sleeves 2 & 3
        #    keeps ev.first AND multi-day eval_step_day bit-exact with incumbent_v9 under BOTH base AND half_edge!
        mnq = load_instrument("MNQ")
        A = lucid_bridge.compute_yardstick(primary)
        eo_i, E_i, fl_i, sn_i = lucid_bridge.build_phase1_tape(primary, A, None, mode="incumbent")
        ev_gen = overlapping_codes_2_and_3_strategy(primary, mnq, {"stop_ticks": 40})
        eo_c, E_c, fl_c, sn_c = lucid_bridge.build_phase1_tape(primary, A, ev_gen, mode="composite")
        # Generic codes 2 & 3 were offset to 5 & 6 so incumbent sleeve names 2/3 stay untouched!
        self.assertEqual((sn_c[2], sn_c[3], sn_c[5], sn_c[6]), ("VORB", "VBreak2", "GEN_5", "GEN_6"))

        for sc_name in ("base", "half_edge"):
            sc = lucid_bridge.SCENARIOS[sc_name]
            P_i, ev_i, _ = lucid_bridge.price_phase1_tape(
                primary, A, eo_i, E_i, fl_i, sn_i, sc, warmup_end_date=primary.dates[30]
            )
            for funded_gen_only in (False, True):
                P_d, ev_d, _ = lucid_bridge.price_phase1_tape(
                    primary, A, eo_c, E_c, fl_c, sn_c, sc, warmup_end_date=primary.dates[30],
                    eval_incumbent_only=True, funded_generic_only=funded_gen_only,
                )
                np.testing.assert_array_equal(ev_d.first, ev_i.first)
                # Verify multi-day eval_step_day continuation replay bit-exact across scored days!
                for d in range(35, 50):
                    self.assertEqual(
                        fleet_sim.eval_step_day(d, 500.0, -1500.0, A, eo_c, E_c, ev_d),
                        fleet_sim.eval_step_day(d, 500.0, -1500.0, A, eo_i, E_i, ev_i),
                    )
                if funded_gen_only:
                    # Incumbent rows masked out on funded book; generic rows active.
                    self.assertTrue(np.all(P_d[fl_c != 0, 0] == 0.0))
                    self.assertTrue(np.any(P_d[fl_c == 0, 0] > 0.0))
                else:
                    # Composite funded book retains both incumbent and generic active rows.
                    self.assertTrue(np.any(P_d[fl_c != 0, 0] > 0.0))
                    self.assertTrue(np.any(P_d[fl_c == 0, 0] > 0.0))
                self.assertGreater(int((P_i[:, 0] > 0).sum()), 0)

        # Public price_phase1_tape with funded_generic_only=True & eval_incumbent_only=False keeps unmasked eval shift under half_edge!
        _, ev_unmasked_he, _ = lucid_bridge.price_phase1_tape(
            primary, A, eo_c, E_c, fl_c, sn_c, lucid_bridge.SCENARIOS["half_edge"],
            warmup_end_date=primary.dates[30], eval_incumbent_only=False, funded_generic_only=False,
        )
        P_fg_only_he, ev_fg_only_he, _ = lucid_bridge.price_phase1_tape(
            primary, A, eo_c, E_c, fl_c, sn_c, lucid_bridge.SCENARIOS["half_edge"],
            warmup_end_date=primary.dates[30], eval_incumbent_only=False, funded_generic_only=True,
        )
        np.testing.assert_array_equal(ev_fg_only_he.fills, ev_unmasked_he.fills)
        np.testing.assert_array_equal(ev_fg_only_he.first, ev_unmasked_he.first)
        self.assertTrue(np.all(P_fg_only_he[fl_c != 0, 0] == 0.0))

        # 4. Full reserved studies exercising BOTH modes ("composite" & "standalone"), eval_mode="incumbent_v48",
        #    all 7 fleet controls, omission/tampering symmetry (incl. explicit-default fleet reservation!), and ledger!
        fleet_ap = {
            "a1": {
                "canary_gate": False,
                "stagger": 1,
                "rebuy_cooldown": 1,
                "freeze_after_fails": 3,
                "freeze_sessions": 2,
                "stop_after_fails": 6,
                "sync_law3_max_pause": 4,
            },
            "a2": {
                "canary_gate": True,
                "stagger": 2,
                "rebuy_cooldown": 2,
                "freeze_after_fails": 2,
                "freeze_sessions": 3,
                "stop_after_fails": 5,
                "sync_law3_max_pause": 8,
            },
        }
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            stage_synthetic_archive(tdp)
            reg_dir = tdp / "registry"
            reg_dir.mkdir()
            reg = registry.Phase1Registry(reg_dir / "phase1_lucid_mnq.jsonl")
            reg.init()
            phys = tdp / "phys.json"
            src_d = tdp / "empty.json"
            src_d.write_text(json.dumps({"sessions": []}))
            tbbo.write_execution_physics(src_d, phys)

            # 4a. Reject incumbent_descendant=False for eval_mode="incumbent_v48" and for fleet overrides.
            for kw in (
                dict(eval_mode="incumbent_v48", arm_policies=None),
                dict(eval_mode="same", arm_policies=fleet_ap),
            ):
                with self.assertRaisesRegex(ValueError, "incumbent_descendant=True"):
                    lucid_bridge.run_phase1_lucid_study(
                        "s_desc_reject", primary, overlapping_codes_2_and_3_strategy, pg, gl,
                        study_s=4, eras=eras, warmup_end_date=primary.dates[30],
                        ledger_path=tdp / "l_desc.jsonl", delta_min=500, max_ruin_prob=0.10, max_outlay=5000,
                        mode="standalone", secondary_grid=secondary, incumbent_descendant=False,
                        B=4, horizon=25, blocks=(5,), git_sha="a" * 40, physics_path=phys,
                        allow_small_b_synthetic=True, **kw,
                    )

            # 4b. Explicit-default fleet reservation (canary_gate=True + defaults) MUST reject caller omitting fleet keys
            #     AND MUST reject incumbent_descendant=False — before strategy_fn or ledger creation!
            default_fleet_payload = lucid_bridge.build_policy_reservation_payload(
                pg, gl, "composite", arm_policies={"a1": {"canary_gate": True}}
            )
            self.assertEqual(set(default_fleet_payload["arm_policies"]["a1"].keys()), lucid_bridge.ALLOWED_ARM_POLICY_KEYS)
            r_def_flt = reg.reserve(
                "explicit_default_fleet_mech", default_fleet_payload, pack_id="p_def_flt",
                dataset_hashes={"u": "a"}, code_version="a" * 40, delta_min=500, max_ruin_prob=0.10, max_outlay=5000,
            )
            with mock.patch.dict(os.environ, {"HARNESS_STATE": str(tdp), "HARNESS_RESERVATION_ID": r_def_flt["reservation_id"]}):
                strat_calls[0] = 0
                l_omit = tdp / "l_omit.jsonl"
                with self.assertRaisesRegex(ValueError, "Fleet-coordination policy presence"):
                    lucid_bridge.run_phase1_lucid_study(
                        "s_omit_flt", primary, overlapping_codes_2_and_3_strategy, pg, gl,
                        study_s=r_def_flt["study_s"], eras=eras, warmup_end_date=primary.dates[30],
                        ledger_path=l_omit, delta_min=500, max_ruin_prob=0.10, max_outlay=5000,
                        mode="composite", secondary_grid=secondary, arm_policies=None,
                        B=4, horizon=25, blocks=(5,), git_sha="a" * 40, physics_path=phys,
                        allow_small_b_synthetic=True,
                    )
                self.assertEqual(strat_calls[0], 0)
                self.assertFalse(l_omit.exists())

                with self.assertRaisesRegex(ValueError, "incumbent_descendant=True"):
                    lucid_bridge.run_phase1_lucid_study(
                        "s_res_desc", primary, overlapping_codes_2_and_3_strategy, pg, gl,
                        study_s=r_def_flt["study_s"], eras=eras, warmup_end_date=primary.dates[30],
                        ledger_path=l_omit, delta_min=500, max_ruin_prob=0.10, max_outlay=5000,
                        mode="composite", secondary_grid=secondary, arm_policies=None,
                        incumbent_descendant=False, B=4, horizon=25, blocks=(5,), git_sha="a" * 40,
                        physics_path=phys, allow_small_b_synthetic=True,
                    )
                self.assertEqual(strat_calls[0], 0)
                self.assertFalse(l_omit.exists())
            reg.complete(r_def_flt["reservation_id"], "KEEP", {})

            # 4b-ii. Reverse direction: caller-only eval_mode="incumbent_v48" against bare reservation AND
            #        caller-only fleet controls against 6-key reservation both fail before strategy_fn or ledger!
            r_bare_rev = reg.reserve(
                "bare_eval_mode_rev_mech", pg, pack_id="p_bare_rev",
                dataset_hashes={"u": "a"}, code_version="a" * 40, delta_min=500, max_ruin_prob=0.10, max_outlay=5000,
            )
            with mock.patch.dict(os.environ, {"HARNESS_STATE": str(tdp), "HARNESS_RESERVATION_ID": r_bare_rev["reservation_id"]}):
                strat_calls[0] = 0
                l_rev1 = tdp / "l_rev1.jsonl"
                with self.assertRaisesRegex(ValueError, "params_hash"):
                    lucid_bridge.run_phase1_lucid_study(
                        "s_caller_em_bare", primary, overlapping_codes_2_and_3_strategy, pg, gl,
                        study_s=r_bare_rev["study_s"], eras=eras, warmup_end_date=primary.dates[30],
                        ledger_path=l_rev1, delta_min=500, max_ruin_prob=0.10, max_outlay=5000,
                        mode="composite", eval_mode="incumbent_v48", secondary_grid=secondary,
                        B=4, horizon=25, blocks=(5,), git_sha="a" * 40, physics_path=phys,
                        allow_small_b_synthetic=True,
                    )
                self.assertEqual(strat_calls[0], 0)
                self.assertFalse(l_rev1.exists())
            reg.complete(r_bare_rev["reservation_id"], "KEEP", {})

            r_six_rev = reg.reserve(
                "six_key_fleet_rev_mech", p6, pack_id="p_six_rev",
                dataset_hashes={"u": "a"}, code_version="a" * 40, delta_min=500, max_ruin_prob=0.10, max_outlay=5000,
            )
            with mock.patch.dict(os.environ, {"HARNESS_STATE": str(tdp), "HARNESS_RESERVATION_ID": r_six_rev["reservation_id"]}):
                strat_calls[0] = 0
                l_rev2 = tdp / "l_rev2.jsonl"
                with self.assertRaisesRegex(ValueError, "Fleet-coordination policy presence"):
                    lucid_bridge.run_phase1_lucid_study(
                        "s_caller_flt_six", primary, overlapping_codes_2_and_3_strategy, pg, gl,
                        study_s=r_six_rev["study_s"], eras=eras, warmup_end_date=primary.dates[30],
                        ledger_path=l_rev2, delta_min=500, max_ruin_prob=0.10, max_outlay=5000,
                        mode="composite", secondary_grid=secondary, arm_policies=fleet_ap,
                        B=4, horizon=25, blocks=(5,), git_sha="a" * 40, physics_path=phys,
                        allow_small_b_synthetic=True,
                    )
                self.assertEqual(strat_calls[0], 0)
                self.assertFalse(l_rev2.exists())
            reg.complete(r_six_rev["reservation_id"], "KEEP", {})

            # 4c. Full reserved studies for BOTH mode="standalone" and mode="composite" under eval_mode="incumbent_v48"
            #     plus all 7 fleet controls; verify tampering/omission rejections, diagnostics, report, and ledger!
            for idx, mode in enumerate(("standalone", "composite")):
                payload = lucid_bridge.build_policy_reservation_payload(
                    pg, gl, mode, arm_policies=fleet_ap, eval_mode="incumbent_v48", fixed={"tag": mode}
                )
                self.assertEqual(payload["eval_mode"], "incumbent_v48")
                r_m = reg.reserve(
                    f"decoupled_{mode}_mech", payload, pack_id=f"p_{mode}",
                    dataset_hashes={"u": "a"}, code_version="a" * 40,
                    delta_min=500, max_ruin_prob=0.10, max_outlay=5000,
                )
                with mock.patch.dict(os.environ, {"HARNESS_STATE": str(tdp), "HARNESS_RESERVATION_ID": r_m["reservation_id"]}):
                    # Omitted eval_mode ("same") fails before strategy_fn and ledger.
                    strat_calls[0] = 0
                    l_bad = tdp / f"l_bad_{mode}.jsonl"
                    with self.assertRaisesRegex(ValueError, "params_hash"):
                        lucid_bridge.run_phase1_lucid_study(
                            f"s_bad_em_{mode}", primary, overlapping_codes_2_and_3_strategy, pg, gl,
                            study_s=r_m["study_s"], eras=eras, warmup_end_date=primary.dates[30],
                            ledger_path=l_bad, delta_min=500, max_ruin_prob=0.10, max_outlay=5000,
                            mode=mode, eval_mode="same", secondary_grid=secondary, arm_policies=fleet_ap,
                            B=4, horizon=25, blocks=(5,), git_sha="a" * 40, physics_path=phys,
                            allow_small_b_synthetic=True,
                        )
                    self.assertEqual(strat_calls[0], 0)
                    self.assertFalse(l_bad.exists())

                    # Tampered fleet control fails before strategy_fn and ledger.
                    bad_flt = {**fleet_ap, "a1": {**fleet_ap["a1"], "rebuy_cooldown": 9}}
                    with self.assertRaisesRegex(ValueError, "params_hash"):
                        lucid_bridge.run_phase1_lucid_study(
                            f"s_bad_flt_{mode}", primary, overlapping_codes_2_and_3_strategy, pg, gl,
                            study_s=r_m["study_s"], eras=eras, warmup_end_date=primary.dates[30],
                            ledger_path=l_bad, delta_min=500, max_ruin_prob=0.10, max_outlay=5000,
                            mode=mode, eval_mode="incumbent_v48", secondary_grid=secondary, arm_policies=bad_flt,
                            B=4, horizon=25, blocks=(5,), git_sha="a" * 40, physics_path=phys,
                            allow_small_b_synthetic=True,
                        )
                    self.assertEqual(strat_calls[0], 0)
                    self.assertFalse(l_bad.exists())

                    # Matching reservation succeeds; spy on diagnostics & scoring to confirm all 7 fleet controls reach both!
                    diag_pols: list[fleet_sim.FleetPolicy] = []
                    sim_pols: list[fleet_sim.FleetPolicy] = []
                    orig_d = lucid_bridge._yearly_diagnostics
                    orig_s = lucid_bridge._simulate_fleet_matrix

                    def spy_d(grid, A_, eo_, E_, P_, ev_, pol_, mask):
                        diag_pols.append(pol_)
                        return orig_d(grid, A_, eo_, E_, P_, ev_, pol_, mask)

                    def spy_s(years, A_, eo_, E_, P_, ev_, pol_):
                        sim_pols.append(pol_)
                        return orig_s(years, A_, eo_, E_, P_, ev_, pol_)

                    l_ok = tdp / f"l_ok_{mode}.jsonl"
                    rep_ok = tdp / f"rep_ok_{mode}.md"
                    with (
                        mock.patch.object(lucid_bridge, "_yearly_diagnostics", side_effect=spy_d),
                        mock.patch.object(lucid_bridge, "_simulate_fleet_matrix", side_effect=spy_s),
                    ):
                        res = lucid_bridge.run_phase1_lucid_study(
                            f"s_ok_{mode}", primary, overlapping_codes_2_and_3_strategy, pg, gl,
                            study_s=r_m["study_s"], eras=eras, warmup_end_date=primary.dates[30],
                            ledger_path=l_ok, delta_min=500, max_ruin_prob=0.10, max_outlay=5000,
                            mode=mode, eval_mode="incumbent_v48", secondary_grid=secondary,
                            arm_policies=fleet_ap, B=4, horizon=25, blocks=(5, 10),
                            git_sha="a" * 40, physics_path=phys, allow_small_b_synthetic=True, report_out=rep_ok,
                        )
                reg.complete(r_m["reservation_id"], res["verdict"], {})

                self.assertEqual(res["eval_mode"], "incumbent_v48")
                if mode == "composite":
                    self.assertIn("a1", res["composite_overlap"])
                else:
                    self.assertEqual(res["composite_overlap"], {})

                # Diagnostics received unmodified incumbent defaults + exact arm a1/a2 fleet controls.
                self.assertEqual(len(diag_pols), 3)
                self.assertEqual((diag_pols[0].canary_gate, diag_pols[0].stagger, diag_pols[0].stop_after_fails), (True, 3, 3))
                self.assertEqual(
                    (diag_pols[1].canary_gate, diag_pols[1].stagger, diag_pols[1].rebuy_cooldown,
                     diag_pols[1].freeze_after_fails, diag_pols[1].freeze_sessions,
                     diag_pols[1].stop_after_fails, diag_pols[1].sync_law3_max_pause),
                    (False, 1, 1, 3, 2, 6, 4),
                )
                self.assertTrue(any(p.canary_gate is False and p.stop_after_fails == 6 and p.rebuy_cooldown == 1 for p in sim_pols))

                # Report & ledger record eval_mode and fleet coordination cleanly with zero open registrations.
                rep_txt = rep_ok.read_text(encoding="utf-8")
                self.assertIn("**Eval mode:** `incumbent_v48`", rep_txt)
                self.assertIn("## Effective Fleet Coordination", rep_txt)
                self.assertIn("| `a1` | `False` | 1 | 1 | 3 | 2 | 6 | 4 |", rep_txt)
                self.assertEqual(stats.TrialLedger(l_ok).verify_chain(), res["ledger_head"])
                l_rows = [json.loads(ln) for ln in l_ok.read_text(encoding="utf-8").splitlines() if ln.strip()]
                opened = {r["trial_id"] for r in l_rows if r.get("status") == "PRE_REGISTERED"}
                closed = {r["trial_id"] for r in l_rows if r.get("status") in ("COMPLETED", "FAILED")}
                self.assertEqual(opened - closed, set())
                pre_a1 = [r["params"] for r in l_rows if r.get("status") == "PRE_REGISTERED" and r.get("hypothesis_id") == "a1"][0]
                self.assertEqual(pre_a1["eval_mode"], "incumbent_v48")
                self.assertEqual(pre_a1["arm_policy"]["stop_after_fails"], 6)
                self.assertEqual(pre_a1["arm_policy"]["freeze_sessions"], 2)

            # 4d. Measurable fleet difference from fleet-coordination override (canary_gate=False vs True on same empty tape).
            def empty_fn(grid, inst, params):
                return np.empty((0, 7), dtype=np.int64)

            res_diff = lucid_bridge.run_phase1_lucid_study(
                "s_fleet_diff", primary, empty_fn, {"no_canary": {"k": 1}}, ["no_canary"],
                study_s=6, eras=eras, warmup_end_date=primary.dates[30],
                ledger_path=tdp / "l_diff.jsonl", delta_min=500, max_ruin_prob=0.10, max_outlay=5000,
                mode="composite", secondary_grid=secondary,
                arm_policies={"no_canary": {"canary_gate": False, "stagger": 1, "stop_after_fails": 6}},
                B=4, horizon=25, blocks=(5,), git_sha="a" * 40, physics_path=phys, allow_small_b_synthetic=True,
            )
            diff_rows = [r for r in res_diff["rows"] if r["arm"] == "no_canary" and r["scenario"] == "base"]
            self.assertTrue(any(abs(r["delta_vs_inc"]) > 1.0 for r in diff_rows))

    def test_bootstrap_stride_and_outlay_budget_controls(self):
        primary = _synthetic_mnq_grid("unadj_dev", seed=51, n_days=140, start="2020-05-01")
        secondary = _synthetic_mnq_grid("nt_backadj", seed=52, n_days=140, start="2020-05-01")
        eras = {
            "era_1": (primary.dates[35], primary.dates[85]),  # 51 sessions
            "era_2": (primary.dates[86], primary.dates[-1]),  # 54 sessions
        }
        strat_calls = [0]

        def empty_fn(grid, inst, params):
            strat_calls[0] += 1
            return np.empty((0, 7), dtype=np.int64)

        def simple_standalone_fn(grid, inst, params):
            strat_calls[0] += 1
            st = int(params.get("stop_ticks", 40))
            ev = [(d, 960, 1, 1, st, 2 * st, 1080) for d in range(30, len(grid.days)) if np.isfinite(grid.C[d, 960])]
            return np.asarray(ev, dtype=np.int64).reshape(-1, 7)

        pg = {"a1": {"stop_ticks": 40}, "a2": {"stop_ticks": 60}}
        gl = ["a1", "a2"]
        ap6 = {"a1": {"f_day_cap_p1": 600.0}, "a2": {"f_day_cap_p1": 900.0}}

        # 1. Default canonical reservation digest stays byte-identical (including -0.0 normalization).
        for ob_zero in (0.0, -0.0):
            p6 = lucid_bridge.build_policy_reservation_payload(
                pg, gl, "composite", arm_policies=ap6, bootstrap_stride=None, outlay_budget=ob_zero
            )
            self.assertNotIn("horizon", p6)
            self.assertNotIn("bootstrap_stride", p6)
            self.assertNotIn("outlay_budget", p6)
            self.assertEqual(
                registry.params_digest(p6),
                "6846d6c2d0e234f772ef186311a67d11d32e3a5dd0ec439ab5348a75195b6591",
            )

        # 2. Invalid horizon / bootstrap_stride / outlay_budget / max_outlay rejected in BOTH builder and runner.
        for bad_kw in (
            dict(horizon=True),
            dict(horizon=0),
            dict(horizon=-5),
            dict(horizon=2.5),
            dict(horizon=25, bootstrap_stride=True),
            dict(horizon=25, bootstrap_stride=0),
            dict(horizon=25, bootstrap_stride=-1),
            dict(horizon=25, bootstrap_stride=2.5),
            dict(horizon=25, bootstrap_stride=26),
            dict(outlay_budget=True, max_outlay=4500.0),
            dict(outlay_budget=-1.0, max_outlay=4500.0),
            dict(outlay_budget=float("nan"), max_outlay=4500.0),
            dict(outlay_budget=float("inf"), max_outlay=4500.0),
            dict(outlay_budget=3500.0),  # missing max_outlay for positive budget
            dict(outlay_budget=3500.0, max_outlay=3000.0),
            dict(outlay_budget=0.0, max_outlay=0.0),
            dict(outlay_budget=0.0, max_outlay=-10.0),
            dict(outlay_budget=0.0, max_outlay=float("nan")),
        ):
            with self.subTest(builder_bad=bad_kw):
                with self.assertRaises(ValueError):
                    lucid_bridge.build_policy_reservation_payload(pg, gl, "composite", **bad_kw)

        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            stage_synthetic_archive(tdp)
            reg_dir = tdp / "registry"
            reg_dir.mkdir()
            reg = registry.Phase1Registry(reg_dir / "phase1_lucid_mnq.jsonl")
            reg.init()
            phys = tdp / "phys.json"
            src_d = tdp / "empty.json"
            src_d.write_text(json.dumps({"sessions": []}))
            tbbo.write_execution_physics(src_d, phys)

            for bad_run in (
                dict(horizon=True),
                dict(horizon=0),
                dict(horizon=25, bootstrap_stride=True),
                dict(horizon=25, bootstrap_stride=0),
                dict(horizon=25, bootstrap_stride=26),
                dict(horizon=25, outlay_budget=True),
                dict(horizon=25, outlay_budget=-1.0),
                dict(horizon=25, outlay_budget=float("nan")),
                dict(horizon=25, outlay_budget=4600.0, max_outlay=4500.0),
                dict(horizon=25, max_outlay=float("inf")),
            ):
                with self.subTest(runner_bad=bad_run):
                    strat_calls[0] = 0
                    l_bad = tdp / "l_bad_val.jsonl"
                    kw = {"max_outlay": 4500.0, **bad_run}
                    with self.assertRaises(ValueError):
                        lucid_bridge.run_phase1_lucid_study(
                            "s_bad_val", primary, empty_fn, pg, gl,
                            study_s=4, eras=eras, warmup_end_date=primary.dates[30],
                            ledger_path=l_bad, delta_min=500, max_ruin_prob=0.10,
                            mode="composite", secondary_grid=secondary, B=4, blocks=(5,),
                            git_sha="a" * 40, physics_path=phys, allow_small_b_synthetic=True, **kw,
                        )
                    self.assertEqual(strat_calls[0], 0)
                    self.assertFalse(l_bad.exists())

            # 3. Default numerical scoring matches explicit (bootstrap_stride=horizon, outlay_budget=-0.0).
            res_def = lucid_bridge.run_phase1_lucid_study(
                "s_def_eq", primary, empty_fn, pg, gl,
                study_s=4, eras=eras, warmup_end_date=primary.dates[30],
                ledger_path=tdp / "l_def_a.jsonl", delta_min=500, max_ruin_prob=0.10, max_outlay=4500.0,
                mode="composite", secondary_grid=secondary, B=4, horizon=25, blocks=(5,),
                git_sha="a" * 40, physics_path=phys, allow_small_b_synthetic=True,
            )
            res_exp = lucid_bridge.run_phase1_lucid_study(
                "s_def_eq", primary, empty_fn, pg, gl,
                study_s=4, eras=eras, warmup_end_date=primary.dates[30],
                ledger_path=tdp / "l_def_b.jsonl", delta_min=500, max_ruin_prob=0.10, max_outlay=4500.0,
                mode="composite", secondary_grid=secondary, B=4, horizon=25, bootstrap_stride=25,
                outlay_budget=-0.0, blocks=(5,), git_sha="a" * 40, physics_path=phys, allow_small_b_synthetic=True,
            )
            self.assertEqual(res_def["rows"], res_exp["rows"])
            self.assertEqual(res_def["verdicts"], res_exp["verdicts"])
            self.assertEqual(res_exp["bootstrap_stride"], 25)
            self.assertEqual(res_exp["outlay_budget"], 0.0)
            self.assertFalse(math.copysign(1.0, res_exp["outlay_budget"]) < 0)

            # 4. Memory allocation guard rejects oversized B * max_K * horizon * 8 BEFORE strategy_fn or ledger!
            strat_calls[0] = 0
            l_mem = tdp / "l_mem.jsonl"
            with mock.patch.object(lucid_bridge, "MAX_BOOTSTRAP_INDEX_BYTES", 1024):
                with self.assertRaisesRegex(ValueError, "MAX_BOOTSTRAP_INDEX_BYTES"):
                    lucid_bridge.run_phase1_lucid_study(
                        "s_mem_fail", primary, empty_fn, pg, gl,
                        study_s=4, eras=eras, warmup_end_date=primary.dates[30],
                        ledger_path=l_mem, delta_min=500, max_ruin_prob=0.10, max_outlay=4500.0,
                        mode="composite", secondary_grid=secondary, B=4, horizon=25, bootstrap_stride=5,
                        blocks=(5,), git_sha="a" * 40, physics_path=phys, allow_small_b_synthetic=True,
                    )
            self.assertEqual(strat_calls[0], 0)
            self.assertFalse(l_mem.exists())

            # 5. Descendant boundary + sequential standalone-to-composite ledger reuse check!
            # 5a. Composite with incumbent_descendant=False rejected before strategy_fn or ledger.
            strat_calls[0] = 0
            l_comp_desc = tdp / "l_comp_desc.jsonl"
            with self.assertRaisesRegex(ValueError, "incumbent_descendant=True"):
                lucid_bridge.run_phase1_lucid_study(
                    "s_comp_desc", primary, empty_fn, pg, gl,
                    study_s=4, eras=eras, warmup_end_date=primary.dates[30],
                    ledger_path=l_comp_desc, delta_min=500, max_ruin_prob=0.10, max_outlay=4500.0,
                    mode="composite", secondary_grid=secondary, incumbent_descendant=False,
                    B=4, horizon=25, bootstrap_stride=5, blocks=(5,), git_sha="a" * 40,
                    physics_path=phys, allow_small_b_synthetic=True,
                )
            self.assertEqual(strat_calls[0], 0)
            self.assertFalse(l_comp_desc.exists())

            # 5b. Novel standalone (incumbent_descendant=False, default policies, eval_mode="same") with
            #     reserved bootstrap_stride + outlay_budget succeeds with 0 prior trials!
            novel_payload = lucid_bridge.build_policy_reservation_payload(
                pg, gl, "standalone", horizon=25, bootstrap_stride=5, outlay_budget=3500.0, max_outlay=4500.0
            )
            self.assertEqual(novel_payload["horizon"], 25)
            self.assertEqual(novel_payload["bootstrap_stride"], 5)
            self.assertEqual(novel_payload["outlay_budget"], 3500.0)
            r_nov = reg.reserve(
                "novel_standalone_stride_mech", novel_payload, pack_id="p_novel_stride",
                dataset_hashes={"u": "a"}, code_version="a" * 40,
                delta_min=500, max_ruin_prob=0.10, max_outlay=4500.0,
            )
            shared_ledger = tdp / "l_shared_reuse.jsonl"
            with mock.patch.dict(os.environ, {"HARNESS_STATE": str(tdp), "HARNESS_RESERVATION_ID": r_nov["reservation_id"]}):
                res_nov = lucid_bridge.run_phase1_lucid_study(
                    "s_nov_ok", primary, simple_standalone_fn, pg, gl,
                    study_s=r_nov["study_s"], eras=eras, warmup_end_date=primary.dates[30],
                    ledger_path=shared_ledger, delta_min=500, max_ruin_prob=0.10, max_outlay=4500.0,
                    mode="standalone", eval_mode="same", secondary_grid=secondary, incumbent_descendant=False,
                    B=4, horizon=25, bootstrap_stride=5, outlay_budget=3500.0, blocks=(5,),
                    git_sha="a" * 40, physics_path=phys, allow_small_b_synthetic=True,
                )
            reg.complete(r_nov["reservation_id"], res_nov["verdict"], {})
            self.assertEqual(res_nov["n_trials"], 2)  # 0 prior trials + 2 arms

            # 5c. Sequential reuse of that 0-prior ledger by an incumbent_descendant=True composite run MUST FAIL
            #     without modifying any existing ledger row!
            before_bytes = shared_ledger.read_bytes()
            with self.assertRaisesRegex(ValueError, "prior trials"):
                lucid_bridge.run_phase1_lucid_study(
                    "s_reuse_fail", primary, empty_fn, pg, gl,
                    study_s=5, eras=eras, warmup_end_date=primary.dates[30],
                    ledger_path=shared_ledger, delta_min=500, max_ruin_prob=0.10, max_outlay=4500.0,
                    mode="composite", secondary_grid=secondary, incumbent_descendant=True,
                    B=4, horizon=25, blocks=(5,), git_sha="a" * 40, physics_path=phys,
                    allow_small_b_synthetic=True,
                )
            self.assertEqual(shared_ledger.read_bytes(), before_bytes)
            self.assertEqual(stats.TrialLedger(shared_ledger).verify_chain(), res_nov["ledger_head"])

            # 5d. Standalone explicit-default fleet reservation isolates the reserved-policy descendant guard
            #     (without being masked by the composite caller guard), rejecting incumbent_descendant=False before strategy_fn/ledger!
            sa_def_flt_payload = lucid_bridge.build_policy_reservation_payload(
                pg, gl, "standalone", arm_policies={"a1": {"canary_gate": True}}
            )
            r_sa_flt = reg.reserve(
                "standalone_explicit_default_fleet_desc_mech", sa_def_flt_payload, pack_id="p_sa_flt",
                dataset_hashes={"u": "a"}, code_version="a" * 40,
                delta_min=500, max_ruin_prob=0.10, max_outlay=4500.0,
            )
            with mock.patch.dict(os.environ, {"HARNESS_STATE": str(tdp), "HARNESS_RESERVATION_ID": r_sa_flt["reservation_id"]}):
                strat_calls[0] = 0
                l_sa_flt = tdp / "l_sa_flt.jsonl"
                with self.assertRaisesRegex(ValueError, "Policy-bearing reservations require incumbent_descendant=True"):
                    lucid_bridge.run_phase1_lucid_study(
                        "s_sa_flt_desc", primary, simple_standalone_fn, pg, gl,
                        study_s=r_sa_flt["study_s"], eras=eras, warmup_end_date=primary.dates[30],
                        ledger_path=l_sa_flt, delta_min=500, max_ruin_prob=0.10, max_outlay=4500.0,
                        mode="standalone", eval_mode="same", secondary_grid=secondary,
                        arm_policies=None, incumbent_descendant=False,
                        B=4, horizon=25, blocks=(5,), git_sha="a" * 40, physics_path=phys,
                        allow_small_b_synthetic=True,
                    )
                self.assertEqual(strat_calls[0], 0)
                self.assertFalse(l_sa_flt.exists())
            reg.complete(r_sa_flt["reservation_id"], "KEEP", {})

            # 6. Symmetric reservation verification: forward omissions/tampering/horizon-change AND reverse caller-only!
            r_bare = reg.reserve(
                "bare_scoring_rev_mech", pg, pack_id="p_bare_sc",
                dataset_hashes={"u": "a"}, code_version="a" * 40,
                delta_min=500, max_ruin_prob=0.10, max_outlay=4500.0,
            )
            with mock.patch.dict(os.environ, {"HARNESS_STATE": str(tdp), "HARNESS_RESERVATION_ID": r_bare["reservation_id"]}):
                for rev_kw in (
                    dict(bootstrap_stride=5, outlay_budget=0.0),
                    dict(bootstrap_stride=None, outlay_budget=3500.0),
                    dict(bootstrap_stride=5, outlay_budget=3500.0),
                ):
                    with self.subTest(reverse_bare=rev_kw):
                        strat_calls[0] = 0
                        l_rev = tdp / "l_rev_bare.jsonl"
                        with self.assertRaisesRegex(ValueError, "params_hash"):
                            lucid_bridge.run_phase1_lucid_study(
                                "s_rev_bare", primary, empty_fn, pg, gl,
                                study_s=r_bare["study_s"], eras=eras, warmup_end_date=primary.dates[30],
                                ledger_path=l_rev, delta_min=500, max_ruin_prob=0.10, max_outlay=4500.0,
                                mode="composite", secondary_grid=secondary, B=4, horizon=25, blocks=(5,),
                                git_sha="a" * 40, physics_path=phys, allow_small_b_synthetic=True, **rev_kw,
                            )
                        self.assertEqual(strat_calls[0], 0)
                        self.assertFalse(l_rev.exists())
            reg.complete(r_bare["reservation_id"], "KEEP", {})

            # 7. Integrated non-live E2E reserved 5-slot proof: horizon=25, bootstrap_stride=5, outlay_budget=3500,
            #    max_outlay=4500, two neighboring arms, canary_gate=False fleet override, temporary registry + report + ledger!
            fleet_ap = {
                "a1": {"canary_gate": False, "stagger": 1},
                "a2": {"canary_gate": False, "stagger": 3},
            }
            full_payload = lucid_bridge.build_policy_reservation_payload(
                pg, gl, "composite", arm_policies=fleet_ap, eval_mode="incumbent_v48",
                horizon=25, bootstrap_stride=5, outlay_budget=3500.0, max_outlay=4500.0,
                fixed={"tag": "e2e_stride_budget"},
            )
            r_e2e = reg.reserve(
                "e2e_stride_budget_mech", full_payload, pack_id="p_e2e_sb",
                dataset_hashes={"u": "a"}, code_version="a" * 40,
                delta_min=500, max_ruin_prob=0.10, max_outlay=4500.0,
            )
            with mock.patch.dict(os.environ, {"HARNESS_STATE": str(tdp), "HARNESS_RESERVATION_ID": r_e2e["reservation_id"]}):
                # Every mismatch (omitted stride, altered stride, omitted budget, altered budget, changed horizon,
                # omitted eval_mode, one-control-vs-two-control) fails BEFORE strategy_fn or ledger creation!
                for tamper_kw in (
                    dict(eval_mode="incumbent_v48", horizon=25, bootstrap_stride=None, outlay_budget=3500.0),
                    dict(eval_mode="incumbent_v48", horizon=25, bootstrap_stride=10, outlay_budget=3500.0),
                    dict(eval_mode="incumbent_v48", horizon=25, bootstrap_stride=5, outlay_budget=0.0),
                    dict(eval_mode="incumbent_v48", horizon=25, bootstrap_stride=5, outlay_budget=3600.0),
                    dict(eval_mode="incumbent_v48", horizon=20, bootstrap_stride=5, outlay_budget=3500.0),
                    dict(eval_mode="same", horizon=25, bootstrap_stride=5, outlay_budget=3500.0),
                    dict(eval_mode="incumbent_v48", horizon=25, bootstrap_stride=None, outlay_budget=0.0),
                ):
                    with self.subTest(tamper=tamper_kw):
                        strat_calls[0] = 0
                        l_tamp = tdp / "l_tamp.jsonl"
                        with self.assertRaisesRegex(ValueError, "params_hash"):
                            lucid_bridge.run_phase1_lucid_study(
                                "s_tamp", primary, empty_fn, pg, gl,
                                study_s=r_e2e["study_s"], eras=eras, warmup_end_date=primary.dates[30],
                                ledger_path=l_tamp, delta_min=500, max_ruin_prob=0.10, max_outlay=4500.0,
                                mode="composite", secondary_grid=secondary, arm_policies=fleet_ap,
                                B=4, blocks=(5, 10), git_sha="a" * 40, physics_path=phys,
                                allow_small_b_synthetic=True, **tamper_kw,
                            )
                        self.assertEqual(strat_calls[0], 0)
                        self.assertFalse(l_tamp.exists())

                # Matching E2E run: spy pass-through _simulate_fleet_matrix shapes AND evaluate_verdict budgets!
                seen_shapes: list[tuple[int, int, int]] = []
                seen_verdict_calls: list[tuple[float, float | None]] = []
                orig_sim = lucid_bridge._simulate_fleet_matrix
                orig_ev = stats.evaluate_verdict

                def spy_sim(years, A_, eo_, E_, P_, ev_, pol_):
                    seen_shapes.append(tuple(years.shape))
                    return orig_sim(years, A_, eo_, E_, P_, ev_, pol_)

                def spy_ev(*args, **kwargs):
                    seen_verdict_calls.append((float(kwargs.get("budget", 0.0)), kwargs.get("max_outlay")))
                    return orig_ev(*args, **kwargs)

                l_e2e = tdp / "l_e2e.jsonl"
                rep_e2e = tdp / "decision_e2e.md"
                with (
                    mock.patch.object(lucid_bridge, "_simulate_fleet_matrix", side_effect=spy_sim),
                    mock.patch.object(stats, "evaluate_verdict", side_effect=spy_ev),
                ):
                    res_e2e = lucid_bridge.run_phase1_lucid_study(
                        "s_e2e_ok", primary, empty_fn, pg, gl,
                        study_s=r_e2e["study_s"], eras=eras, warmup_end_date=primary.dates[30],
                        ledger_path=l_e2e, delta_min=500, max_ruin_prob=0.10, max_outlay=4500.0,
                        mode="composite", eval_mode="incumbent_v48", secondary_grid=secondary,
                        arm_policies=fleet_ap, B=4, horizon=25, bootstrap_stride=5, outlay_budget=3500.0,
                        blocks=(5, 10), git_sha="a" * 40, physics_path=phys, allow_small_b_synthetic=True,
                        report_out=rep_e2e,
                    )
            reg.complete(r_e2e["reservation_id"], res_e2e["verdict"], {})
            self.assertEqual(reg.status()["open_reservations"], [])

            # 51-session and 54-session eras both yield K=11 starts at stride=5 (vs K=3 at stride=25), B stays 4!
            self.assertTrue(seen_shapes)
            self.assertEqual(set(seen_shapes), {(4, 11, 25)})
            # Compare against default stride=25 (K=3 starts) on same eras:
            default_shapes: list[tuple[int, int, int]] = []
            with mock.patch.object(
                lucid_bridge, "_simulate_fleet_matrix",
                side_effect=lambda y, *a: (default_shapes.append(tuple(y.shape)), orig_sim(y, *a))[1],
            ):
                lucid_bridge.run_phase1_lucid_study(
                    "s_e2e_def", primary, empty_fn, pg, gl,
                    study_s=9, eras=eras, warmup_end_date=primary.dates[30],
                    ledger_path=tdp / "l_e2e_def.jsonl", delta_min=500, max_ruin_prob=0.10, max_outlay=4500.0,
                    mode="composite", secondary_grid=secondary, arm_policies=fleet_ap,
                    B=4, horizon=25, blocks=(5, 10), git_sha="a" * 40, physics_path=phys, allow_small_b_synthetic=True,
                )
            self.assertEqual(set(default_shapes), {(4, 3, 25)})
            # vs_inc calls received budget=3500.0 & max_outlay=None; vs_zero calls received budget=0.0 & max_outlay=4500.0!
            inc_calls = [c for c in seen_verdict_calls if c[1] is None]
            zero_calls = [c for c in seen_verdict_calls if c[1] is not None]
            self.assertEqual(len(inc_calls), 4)   # 2 arms x (base + target_first)
            self.assertEqual(len(zero_calls), 4)
            self.assertTrue(all(b == 3500.0 for b, _ in inc_calls))
            self.assertTrue(all(b == 0.0 and mo == 4500.0 for b, mo in zero_calls))

            # Exact provenance in result, ledger (0 open trials, verified chain), and report (including fractional cent)!
            self.assertEqual((res_e2e["horizon"], res_e2e["bootstrap_stride"], res_e2e["outlay_budget"]), (25, 5, 3500.0))
            self.assertEqual(stats.TrialLedger(l_e2e).verify_chain(), res_e2e["ledger_head"])
            l_rows = [json.loads(ln) for ln in l_e2e.read_text(encoding="utf-8").splitlines() if ln.strip()]
            opened = {r["trial_id"] for r in l_rows if r.get("status") == "PRE_REGISTERED"}
            closed = {r["trial_id"] for r in l_rows if r.get("status") in ("COMPLETED", "FAILED")}
            self.assertEqual(opened - closed, set())
            for r in l_rows:
                if r.get("status") == "PRE_REGISTERED":
                    self.assertEqual(r["params"]["horizon"], 25)
                    self.assertEqual(r["params"]["bootstrap_stride"], 5)
                    self.assertEqual(r["params"]["outlay_budget"], 3500.0)
            rep_txt = rep_e2e.read_text(encoding="utf-8")
            self.assertIn("`horizon=25`", rep_txt)
            self.assertIn("`stride=5`", rep_txt)
            self.assertIn("`outlay_budget=$3,500.00`", rep_txt)

            # Fractional-cent outlay_budget precision preserved verbatim via repr in ledger, result, and report!
            frac_budget = 3500.125
            rep_frac = tdp / "decision_frac.md"
            l_frac = tdp / "l_frac.jsonl"
            res_frac = lucid_bridge.run_phase1_lucid_study(
                "s_frac", primary, empty_fn, pg, gl,
                study_s=10, eras=eras, warmup_end_date=primary.dates[30],
                ledger_path=l_frac, delta_min=500, max_ruin_prob=0.10, max_outlay=4500.0,
                mode="composite", secondary_grid=secondary, B=4, horizon=25, bootstrap_stride=5,
                outlay_budget=frac_budget, blocks=(5,), git_sha="a" * 40, physics_path=phys,
                allow_small_b_synthetic=True, report_out=rep_frac,
            )
            self.assertEqual(res_frac["outlay_budget"], frac_budget)
            self.assertIn(f"`outlay_budget=${frac_budget!r}`", rep_frac.read_text(encoding="utf-8"))
            frac_rows = [json.loads(ln) for ln in l_frac.read_text(encoding="utf-8").splitlines() if ln.strip()]
            self.assertTrue(any(
                r.get("status") == "PRE_REGISTERED" and r["params"]["outlay_budget"] == frac_budget
                for r in frac_rows
            ))

            # Short-era circular sampling (len(idx)=15 < horizon=25): K=3 at stride=5, K=1 at stride=25.
            short_eras = {"era_short": (primary.dates[35], primary.dates[49])}
            short_shapes: list[tuple[int, int, int]] = []
            with mock.patch.object(
                lucid_bridge, "_simulate_fleet_matrix",
                side_effect=lambda y, *a: (short_shapes.append(tuple(y.shape)), orig_sim(y, *a))[1],
            ):
                lucid_bridge.run_phase1_lucid_study(
                    "s_short_era", primary, empty_fn, pg, gl,
                    study_s=11, eras=short_eras, warmup_end_date=primary.dates[30],
                    ledger_path=tdp / "l_short.jsonl", delta_min=500, max_ruin_prob=0.10, max_outlay=4500.0,
                    mode="composite", secondary_grid=secondary, B=4, horizon=25, bootstrap_stride=5,
                    blocks=(5,), git_sha="a" * 40, physics_path=phys, allow_small_b_synthetic=True,
                )
            self.assertEqual(set(short_shapes), {(4, 3, 25)})

    def test_outlay_budget_boundaries_and_additive_stride_calibration(self):
        primary = _synthetic_mnq_grid("unadj_dev", seed=61, n_days=140, start="2020-05-01")
        secondary = _synthetic_mnq_grid("nt_backadj", seed=62, n_days=140, start="2020-05-01")
        eras = {
            "era_1": (primary.dates[35], primary.dates[85]),
            "era_2": (primary.dates[86], primary.dates[-1]),
        }
        pg = {"a1": {"k": 1}, "a2": {"k": 2}}
        gl = ["a1", "a2"]
        arm_policies = {"a1": {"f_risk2": 0.11}, "a2": {"f_risk2": 0.12}}

        def empty_fn(grid, inst, params):
            return np.empty((0, 7), dtype=np.int64)

        def run_controlled_case(
            tdp: Path,
            name: str,
            *,
            base_outlay: float = 1750.0,
            cand_outlay: float = 1750.0,
            outlay_budget: float = 0.0,
            max_outlay: float = 4500.0,
            base_ruin: float = 0.0,
            cand_ruin: float = 0.0,
            max_ruin_prob: float = 0.05,
            fail_stress: bool = False,
            flip_target_first: bool = False,
        ) -> dict:
            phys = tdp / "phys.json"
            B = 200  # enough for s=4 (alpha_4 = 0.005 -> 1/201 < 0.005)
            # Track which scenario is currently running via priced lookup or simple call-order stub:
            # _simulate_fleet_matrix receives (years, A, eo, E, P, ev, pol_use). Identify arm via pol_use.f_risk2
            # and stress/target_first via ev.real_fee / ev.stop_first / slip.
            def fake_sim(years, A_, eo_, E_, P_, ev_, pol_):
                b, k = years.shape[0], years.shape[1]
                is_cand = abs(pol_.f_risk2 - 0.10) > 1e-6
                # Distinct deterministic variation across replicates b so se > 0 and p_adj = 1/(B+1) <= alpha_4!
                jitter = np.linspace(-50.0, 50.0, b)[:, None]
                if not is_cand:
                    cash = np.full((b, k), 1000.0) + jitter
                    return cash, {
                        "mean": 1000.0, "mean_per_day": 1000.0 / 25.0,
                        "P05": 950.0, "P10": 960.0, "P50": 1000.0, "P90": 1040.0,
                        "p_zero_payouts": 0.0, "p_ruin": base_ruin, "worst5_outlay": base_outlay,
                    }
                outlay = cand_outlay
                mean_cash = 3000.0
                if fail_stress and pol_.real_rt_fee > 3.0:
                    mean_cash = -200.0
                if flip_target_first and not ev_.stop_first:
                    outlay = max(base_outlay, outlay_budget) + 50.0
                cash = np.full((b, k), mean_cash) + jitter * 1.1
                return cash, {
                    "mean": mean_cash, "mean_per_day": mean_cash / 25.0,
                    "P05": mean_cash - 50.0, "P10": mean_cash - 40.0, "P50": mean_cash, "P90": mean_cash + 40.0,
                    "p_zero_payouts": 0.0, "p_ruin": cand_ruin, "worst5_outlay": outlay,
                }

            with mock.patch.object(lucid_bridge, "_simulate_fleet_matrix", side_effect=fake_sim):
                return lucid_bridge.run_phase1_lucid_study(
                    name, primary, empty_fn, pg, gl,
                    study_s=4, eras=eras, warmup_end_date=primary.dates[30],
                    ledger_path=tdp / f"l_{name}.jsonl", delta_min=500.0,
                    max_ruin_prob=max_ruin_prob, max_outlay=max_outlay,
                    mode="composite", secondary_grid=secondary, arm_policies=arm_policies,
                    B=B, horizon=25, outlay_budget=outlay_budget, blocks=(5, 10),
                    git_sha="a" * 40, physics_path=phys, allow_small_b_synthetic=True,
                )

        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            src_d = tdp / "empty.json"
            src_d.write_text(json.dumps({"sessions": []}))
            tbbo.write_execution_physics(src_d, tdp / "phys.json")

            # 1. Exact relative worst-5% outlay boundary cases (limit = max(base, budget) + 0.005):
            r_no_bud = run_controlled_case(tdp, "no_bud_ok", base_outlay=1750.0, cand_outlay=1750.004, outlay_budget=0.0)
            self.assertEqual(r_no_bud["verdict"], stats.CHANGE)

            r_bud_ok = run_controlled_case(tdp, "bud_tol_ok", base_outlay=1750.0, cand_outlay=3500.005, outlay_budget=3500.0)
            self.assertEqual(r_bud_ok["verdict"], stats.CHANGE)

            r_bud_fail = run_controlled_case(tdp, "bud_tol_fail", base_outlay=1750.0, cand_outlay=3500.006, outlay_budget=3500.0)
            self.assertEqual(r_bud_fail["verdict"], stats.KEEP)
            self.assertTrue(any("worst-5% outlay rises" in x for x in r_bud_fail["verdicts"]["a1"]["reasons"]))

            # Discriminating max(base, budget) case: base=3600 > budget=3500, cand=3550 MUST pass!
            r_max_rule = run_controlled_case(tdp, "max_rule_ok", base_outlay=3600.0, cand_outlay=3550.0, outlay_budget=3500.0)
            self.assertEqual(r_max_rule["verdict"], stats.CHANGE)

            # Direct stats.evaluate_verdict cross-check across the same boundary cases!
            prim_ok = {e: {L: {"mean": 2000.0, "adj_lower": 1500.0, "upper": 2500.0} for L in (5, 10)} for e in eras}
            sec_ok = {e: 1000.0 for e in eras}
            str_ok = {s: {e: {"net_cash": 1000.0, "delta": 500.0} for e in eras} for s in lucid_bridge.MANDATORY_STRESSES}
            for base_o, bud_o, cand_o, exp_v in (
                (1750.0, 0.0, 1750.004, stats.CHANGE),
                (1750.0, 3500.0, 3500.005, stats.CHANGE),
                (1750.0, 3500.0, 3500.006, stats.KEEP),
                (3600.0, 3500.0, 3550.0, stats.CHANGE),
            ):
                rk = {e: {"cand": {"p_ruin": 0.0, "worst5_outlay": cand_o}, "base": {"p_ruin": 0.0, "worst5_outlay": base_o}} for e in eras}
                v_dir, _ = stats.evaluate_verdict(
                    500.0, prim_ok, sec_ok, str_ok, rk, True, budget=bud_o,
                    eras=tuple(eras), blocks=(5, 10), stresses_list=lucid_bridge.MANDATORY_STRESSES, require_secondary=True,
                )
                self.assertEqual(v_dir, exp_v)

            # 2. Independent risk/stress/target_first gates stay strictly enforced even with outlay_budget:
            # Absolute vs_zero max_outlay fails when base=4600 permits vs_inc (4550 <= 4600) but cand > max_outlay=4500!
            r_abs_out = run_controlled_case(tdp, "abs_out_fail", base_outlay=4600.0, cand_outlay=4550.0, outlay_budget=3500.0, max_outlay=4500.0)
            self.assertEqual(r_abs_out["verdict"], stats.KEEP)
            self.assertTrue(any("[vs_zero]" in x and "worst-5% outlay exceeds" in x for x in r_abs_out["verdicts"]["a1"]["reasons"]))

            r_ruin_inc = run_controlled_case(tdp, "ruin_inc_fail", base_ruin=0.01, cand_ruin=0.02, outlay_budget=3500.0, max_ruin_prob=0.05)
            self.assertEqual(r_ruin_inc["verdict"], stats.KEEP)
            self.assertTrue(any("[vs_inc]" in x and "P(ruin) rises" in x for x in r_ruin_inc["verdicts"]["a1"]["reasons"]))

            r_ruin_zero = run_controlled_case(tdp, "ruin_zero_fail", base_ruin=0.08, cand_ruin=0.06, outlay_budget=3500.0, max_ruin_prob=0.05)
            self.assertEqual(r_ruin_zero["verdict"], stats.KEEP)
            self.assertTrue(any("[vs_zero]" in x and "P(ruin) exceeds" in x for x in r_ruin_zero["verdicts"]["a1"]["reasons"]))

            r_stress = run_controlled_case(tdp, "stress_fail", base_outlay=1750.0, cand_outlay=3000.0, outlay_budget=3500.0, fail_stress=True)
            self.assertEqual(r_stress["verdict"], stats.KEEP)
            self.assertTrue(any("all_in_3.30" in x for x in r_stress["verdicts"]["a1"]["reasons"]))

            r_tf = run_controlled_case(tdp, "tf_flip", base_outlay=1750.0, cand_outlay=3000.0, outlay_budget=3500.0, flip_target_first=True)
            self.assertEqual(r_tf["verdict"], stats.INSUFFICIENT)
            self.assertTrue(any("target_first decision flip" in x for x in r_tf["verdicts"]["a1"]["reasons"]))

        # 3. Reproducible seeded correlated additive calibration regression on non-divisible era (n=668, L=21).
        noise = np.random.default_rng(5).normal(0, 20, size=(200, 668 + 5)).cumsum(axis=1)
        eras_add = 1.0 + noise[:, 5:] - noise[:, :-5]
        covs = {}
        for st, exp_k in ((252, 3), (42, 16), (21, 32)):
            paths = stats.era_bootstrap_paths(668, 21, horizon=252, stride=st, B=200, seed=1)
            self.assertEqual(paths.shape, (200, exp_k, 252))
            visits = np.array([np.bincount(row, minlength=668) / exp_k for row in paths.reshape(200, -1)], dtype=np.float64)
            means = eras_add @ visits.T
            lows = np.quantile(means, 0.05, axis=1)
            highs = np.quantile(means, 0.95, axis=1)
            covs[st] = float(np.mean((lows <= 252.0) & (252.0 <= highs)))
            self.assertTrue(0.78 < covs[st] < 0.97, f"stride={st} coverage={covs[st]}")
        # On divisible n=1008, stride=252 and stride=21 yield identical bootstrap replicate means!
        p_div_252 = stats.era_bootstrap_paths(1008, 21, horizon=252, stride=252, B=20, seed=3)
        p_div_21 = stats.era_bootstrap_paths(1008, 21, horizon=252, stride=21, B=20, seed=3)
        w252 = np.array([np.bincount(r, minlength=1008) / 4.0 for r in p_div_252.reshape(20, -1)])
        w21 = np.array([np.bincount(r, minlength=1008) / 48.0 for r in p_div_21.reshape(20, -1)])
        np.testing.assert_allclose(w252, w21, rtol=0, atol=1e-12)

    def test_measured_1_per_leg_pricing_generic_code_collision_and_verdict_invariance(self):
        from harness import studies

        self.assertIn("measured_1", lucid_bridge.SCENARIOS)
        self.assertNotIn("measured_1", lucid_bridge.MANDATORY_STRESSES)

        # Build deterministic 1-day grid with 4 clean trades hitting stop (why=1), target (why=2),
        # code-2 timed exit (why=3), and code-3 timed exit (why=3) across standalone generic codes 2 and 3
        # (which collide numerically with VORB=2 and VBreak2=3!).
        O = np.full((1, 1381), 20000.0, dtype=np.float64)
        H = np.full((1, 1381), 20001.0, dtype=np.float64)
        L = np.full((1, 1381), 19999.0, dtype=np.float64)
        C = np.full((1, 1381), 20000.0, dtype=np.float64)
        V = np.full((1, 1381), 100.0, dtype=np.float64)
        # Trade 0 (dec_m=950 -> fills bar 951, stop hit bar 951): LONG stop_ticks=20 (5.0 pts), target_ticks=40 (10.0 pts)
        L[0, 951] = 19990.0
        # Trade 1 (dec_m=970 -> fills bar 971, target hit bar 971; limit target never slips!)
        H[0, 971] = 20015.0
        # Trade 2 (dec_m=990, code=2 -> flat bars through VORB cutoff 1095 -> timed exit why=3)
        # Trade 3 (dec_m=1140, code=3 -> inside VBreak2 window [1110, 1275), flat bars through cutoff 1290 -> timed exit why=3)
        grid = data.BarGrid(
            days=np.array(["2021-01-04"], dtype="datetime64[D]").astype(np.int64),
            dates=["2021-01-04"],
            O=O, H=H, L=L, C=C, V=V,
            ref=np.array([61], dtype=np.int64),
            session_end=np.array([1380], dtype=np.int64),
            is_shortened=np.zeros(1, dtype=bool),
            dataset_id="synth_measured_1",
            cutoff_utc=data.RESEARCH[1],
            symbol="MNQ",
        )
        A = np.array([100.0], dtype=np.float64)
        eo = np.array([0, 4], dtype=np.int64)
        E_base = np.array([
            [0.0, 950.0, 2.0, 1.0, 20.0, 40.0, 1095.0],
            [0.0, 970.0, 2.0, 1.0, 20.0, 40.0, 1095.0],
            [0.0, 990.0, 2.0, 1.0, 20.0, 40.0, 1095.0],
            [0.0, 1140.0, 3.0, 1.0, 20.0, 40.0, 1290.0],
        ], dtype=np.float64)
        sc_m1 = lucid_bridge.SCENARIOS["measured_1"]

        # The same numeric codes identify different sleeves on incumbent and generic tapes.
        P_inc, ev_inc, _ = lucid_bridge.price_phase1_tape(
            grid, A, eo, E_base, np.array([1, 1, 1, 1], dtype=np.int8),
            {2: "VORB", 3: "VBreak2"}, sc_m1, warmup_end_date="2021-01-04",
        )
        P_gen, ev_gen, _ = lucid_bridge.price_phase1_tape(
            grid, A, eo, E_base, np.array([0, 0, 0, 0], dtype=np.int8),
            {2: "GEN_2", 3: "GEN_3"}, sc_m1, warmup_end_date="2021-01-04",
        )
        # Zero-slip baseline for exact per-trade tick diff verification (P[:, 2] is points; TICK = 0.25 pts/tick).
        # Brackets anchor to filled entry, so stop diff = stop_slip, target diff = 0.0, timed diff = entry_slip + timed_slip!
        P_zero, _, _ = lucid_bridge.price_phase1_tape(
            grid, A, eo, E_base, np.array([0, 0, 0, 0], dtype=np.int8),
            {2: "GEN_2", 3: "GEN_3"}, lucid_bridge.SCENARIOS["base"], warmup_end_date="2021-01-04",
        )
        self.assertEqual(P_inc[:, 3].astype(int).tolist(), [1, 2, 3, 3])
        self.assertEqual(P_gen[:, 3].astype(int).tolist(), [1, 2, 3, 3])
        np.testing.assert_allclose((P_zero[:, 2] - P_inc[:, 2]) / 0.25, [0.0, 0.0, 6.5 + 0.5, 1.5 + 2.5], atol=1e-9)
        np.testing.assert_allclose((P_zero[:, 2] - P_gen[:, 2]) / 0.25, [0.25, 0.0, 1.5 + 2.5, 1.5 + 2.5], atol=1e-9)
        # Eval book must also apply exact sleeve-name-resolved entry prices AND distinct timed/stop arrays (catching any timed<->stop swap).
        np.testing.assert_allclose(
            ev_inc.fills[:, 1],
            [20000.0 + 6.5 * 0.25, 20000.0 + 6.5 * 0.25, 20000.0 + 6.5 * 0.25, 20000.0 + 1.5 * 0.25],
            atol=1e-9,
        )
        np.testing.assert_allclose(
            ev_gen.fills[:, 1],
            [20000.0 + 1.5 * 0.25] * 4,
            atol=1e-9,
        )
        np.testing.assert_allclose(ev_inc.timed, [0.0, 0.0, 0.5, 2.5], atol=1e-9)
        np.testing.assert_allclose(ev_inc.stop, [0.0, 0.0, 0.0, 0.25], atol=1e-9)
        np.testing.assert_allclose(ev_gen.timed, [0.0, 0.0, 2.5, 2.5], atol=1e-9)
        np.testing.assert_allclose(ev_gen.stop, [0.0, 0.0, 0.25, 0.25], atol=1e-9)
        with self.assertRaises(ValueError):
            lucid_bridge.price_phase1_tape(
                grid, A, eo, E_base, np.array([1, 1, 1, 1], dtype=np.int8),
                {2: "VORB", 3: "VBreak2"}, {**sc_m1, "friction": "unknown_world"}, warmup_end_date="2021-01-04",
            )

        # 3. Adding measured_1 to lucid_bridge.SCENARIOS leaves MANDATORY_STRESSES admission verdicts identical.
        primary = _synthetic_mnq_grid("unadj_dev", seed=10, n_days=150, start="2020-05-01")
        secondary = _synthetic_mnq_grid("nt_backadj", seed=11, n_days=150, start="2020-05-01")
        eras = {"era_1": (primary.dates[30], primary.dates[85]), "era_2": (primary.dates[86], primary.dates[-1])}
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            phys = tdp / "execution_physics.json"
            src_d = tdp / "empty.json"
            src_d.write_text(json.dumps({"sessions": []}))
            tbbo.write_execution_physics(src_d, phys)
            r_with = lucid_bridge.run_phase1_lucid_study(
                "s_m1_with", primary, _simple_causal_strategy,
                {"a1": {"stop_ticks": 40, "target_ticks": 80}}, ["a1"],
                study_s=4, eras=eras, warmup_end_date=primary.dates[25],
                ledger_path=tdp / "l_with.jsonl", delta_min=500, max_ruin_prob=0.10, max_outlay=5000,
                mode="composite", secondary_grid=secondary, B=8, horizon=30, blocks=(5, 10),
                git_sha="d" * 40, physics_path=phys, allow_small_b_synthetic=True,
            )
            orig_sc = {k: v for k, v in lucid_bridge.SCENARIOS.items() if k != "measured_1"}
            with mock.patch.object(lucid_bridge, "SCENARIOS", orig_sc):
                r_without = lucid_bridge.run_phase1_lucid_study(
                    "s_m1_without", primary, _simple_causal_strategy,
                    {"a1": {"stop_ticks": 40, "target_ticks": 80}}, ["a1"],
                    study_s=4, eras=eras, warmup_end_date=primary.dates[25],
                    ledger_path=tdp / "l_without.jsonl", delta_min=500, max_ruin_prob=0.10, max_outlay=5000,
                    mode="composite", secondary_grid=secondary, B=8, horizon=30, blocks=(5, 10),
                    git_sha="d" * 40, physics_path=phys, allow_small_b_synthetic=True,
                )
            self.assertEqual(r_with["verdict"], r_without["verdict"])
            self.assertEqual(r_with["verdicts"], r_without["verdicts"])
            # Double-check MEASURED_1 single source of truth is imported directly from harness.studies.
            self.assertIs(lucid_bridge.MEASURED_1, studies.MEASURED_1)

    def test_sandbox_sweep_headroom_and_slot_admission_portable(self):
        ws = Path(__file__).resolve().parents[1]
        sb = str(ws / "scripts" / "sandbox.sh")
        with tempfile.TemporaryDirectory(prefix="phase1_port_adm_") as td:
            tdp = Path(td)
            state = tdp / "state"
            state.mkdir(parents=True)
            low_mem = tdp / "meminfo_low"
            low_mem.write_text("MemTotal:       32768000 kB\nMemAvailable:    4194304 kB\n", encoding="utf-8")
            high_mem = tdp / "meminfo_high"
            high_mem.write_text("MemTotal:       67108864 kB\nMemAvailable:   67108864 kB\n", encoding="utf-8")
            base_env = {**os.environ, "HARNESS_STATE": str(state), "HARNESS_MEMINFO_PATH": str(high_mem)}

            # Invalid numeric / finite / positive thresholds and HARNESS_SWEEP_SLOTS!=1 must exit 2.
            for label, overrides in (
                ("mem_zero", {"HARNESS_MIN_MEM_AVAIL_GIB": "0"}),
                ("mem_neg", {"HARNESS_MIN_MEM_AVAIL_GIB": "-1"}),
                ("mem_alpha", {"HARNESS_MIN_MEM_AVAIL_GIB": "abc"}),
                ("mem_nan", {"HARNESS_MIN_MEM_AVAIL_GIB": "nan"}),
                ("mem_inf", {"HARNESS_MIN_MEM_AVAIL_GIB": "inf"}),
                ("disk_zero", {"HARNESS_MIN_DISK_FREE_GIB": "0"}),
                ("disk_nan", {"HARNESS_MIN_DISK_FREE_GIB": "nan"}),
                ("poll_zero", {"HARNESS_HEADROOM_POLL_SEC": "0"}),
                ("poll_neg", {"HARNESS_HEADROOM_POLL_SEC": "-1"}),
                ("slots_two", {"HARNESS_SWEEP_SLOTS": "2"}),
            ):
                with self.subTest(case=label):
                    r = subprocess.run(
                        [sb, "--mode=sweep", "--allow-high-load", "--", "true"],
                        env={**base_env, **overrides}, capture_output=True, text=True,
                    )
                    self.assertEqual(r.returncode, 2, (r.stdout, r.stderr))

            # Memory headroom below threshold -> exit 46 EVEN WITH --allow-high-load (disk threshold relaxed for CI runners).
            r_mem = subprocess.run(
                [sb, "--mode=sweep", "--allow-high-load", "--", "true"],
                env={
                    **base_env,
                    "HARNESS_MIN_DISK_FREE_GIB": "0.0001",
                    "HARNESS_MIN_MEM_AVAIL_GIB": "8",
                    "HARNESS_MEMINFO_PATH": str(low_mem),
                },
                capture_output=True, text=True,
            )
            self.assertEqual(r_mem.returncode, 46, (r_mem.stdout, r_mem.stderr))
            self.assertIn("BLOCKED_MEMORY_HEADROOM", r_mem.stderr)

            # Missing/unreadable HARNESS_MEMINFO_PATH -> fail closed exit 46.
            r_missing = subprocess.run(
                [sb, "--mode=sweep", "--allow-high-load", "--", "true"],
                env={
                    **base_env,
                    "HARNESS_MIN_DISK_FREE_GIB": "0.0001",
                    "HARNESS_MEMINFO_PATH": str(tdp / "nonexistent_meminfo"),
                },
                capture_output=True, text=True,
            )
            self.assertEqual(r_missing.returncode, 46, (r_missing.stdout, r_missing.stderr))
            self.assertIn("BLOCKED_MEMORY_HEADROOM", r_missing.stderr)

            # Free disk below threshold -> exit 42 EVEN WITH --allow-high-load.
            r_disk = subprocess.run(
                [sb, "--mode=sweep", "--allow-high-load", "--", "true"],
                env={**base_env, "HARNESS_MIN_DISK_FREE_GIB": "999999"},
                capture_output=True, text=True,
            )
            self.assertEqual(r_disk.returncode, 42, (r_disk.stdout, r_disk.stderr))
            self.assertIn("BLOCKED_DISK_HEADROOM", r_disk.stderr)

    def test_general_quick_and_build_isolate_phase3_and_registry(self):
        sandbox = Path(__file__).resolve().parents[1] / "scripts/sandbox.sh"
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            state = root / "state"
            phase3 = state / "data/phase3"
            registries = state / "registry"
            phase3.mkdir(parents=True)
            private = registries / "private_exam"
            private.mkdir(parents=True)
            raw, hub = root / "raw", root / "independent_hub"
            raw.mkdir()
            external = root / "external"
            external.mkdir()
            (hub / "equities").mkdir(parents=True)
            (hub / "equities/alpaca").symlink_to(external, target_is_directory=True)
            runner = root / "systemd-run"
            runner.write_text('#!/bin/sh\nprintf "%s\\n" "$@"\n')
            runner.chmod(0o700)
            env = {**os.environ, "HARNESS_STATE": str(state), "PATH": f"{root}:{os.environ['PATH']}",
                   "MARKET_DATA_ROOT": str(raw), "MARKET_DATA_HUB": str(hub)}
            for mode in ("quick", "build"):
                cmd = [sandbox, f"--mode={mode}", "--phase"]
                with self.subTest(mode=mode):
                    proc = subprocess.run([*cmd, "phase1", "--", "true"], env=env,
                                          capture_output=True, text=True, check=True)
                    args = proc.stdout.splitlines()
                    binds = args[args.index(str(state)) + 2:args.index("--chdir")]
                    self.assertIn(("--tmpfs", str(phase3)), list(zip(binds, binds[1:])))
                    self.assertIn(("--ro-bind", str(registries), str(registries)), list(zip(binds, binds[1:], binds[2:])))
                    mounts = {dst for flag, dst in zip(binds, binds[1:]) if flag == "--tmpfs"}
                    self.assertIn(str(private), mounts)
                    for path in (raw, hub, external):
                        self.assertEqual(str(path) in mounts, mode == "quick")
                    denied = subprocess.run([*cmd, "phase2", "--", "true"], env=env, capture_output=True, text=True)
                    self.assertEqual(denied.returncode, 2)
                    self.assertIn("requires --worker-pack", denied.stderr)

    def test_sandbox_and_worker_static_invariants_portable(self):
        ws = Path(__file__).resolve().parents[1]
        sb_txt = (ws / "scripts" / "sandbox.sh").read_text(encoding="utf-8")
        wk_txt = (ws / "scripts" / "run_phase1_worker.sh").read_text(encoding="utf-8")
        for forbidden in ("BLOCKED_TRADING_HOURS", "HARNESS_NOW_CT", "exit 43", ".claude-da{", ".codex-da{"):
            self.assertNotIn(forbidden, sb_txt)
        self.assertIn("LIMIT=43200", sb_txt)
        self.assertIn('--tmpfs "$REAL_HOME_CANON"', sb_txt)
        self.assertIn('PYTHONUSERBASE="$REAL_HOME_CANON/.local"', sb_txt)
        self.assertIn("_EXPOSED_BIND_DST", sb_txt)
        self.assertIn('--tmpfs "$STATE/.build/workers"', sb_txt)
        self.assertNotIn('--bind "$WORKER_BUILD" "$WORKER_BUILD"', sb_txt)
        for cache_bind in ('--bind "$TMP_BIND" "$TMP_BIND"', '--bind "$DOTNET_HOME_BIND" "$DOTNET_HOME_BIND"', '--bind "$NUMBA_BIND" "$NUMBA_BIND"'):
            self.assertIn(cache_bind, sb_txt)
        self.assertIn('"${CLAUDE_HOME:-}"', sb_txt)
        self.assertIn('"${CLAUDE_DA_HOME:-}"', sb_txt)
        self.assertIn('CLAUDE_DA_HOME="$AGENT_CONFIG_DIR"', sb_txt)
        self.assertIn('"${CLAUDE_DA3_HOME:-}"', sb_txt)
        self.assertIn('CLAUDE_DA3_HOME="$AGENT_CONFIG_DIR"', sb_txt)
        self.assertIn('if [[ -n "$AUTH_TMP" ]]; then rm -rf "$AUTH_TMP"; fi', wk_txt)
        for forbidden_wk in ("claude-da4", "claude-da2", "claude-da5", "PROFILES=("):
            self.assertNotIn(forbidden_wk, wk_txt)
        # Ensure only `claude`, `claude-da`, and `claude-da3` (never other claude-da* wrappers or bare `claude -p`) appear in executable lines.
        wk_code = "\n".join(ln for ln in wk_txt.splitlines() if not ln.lstrip().startswith("#"))
        self.assertNotRegex(wk_code, r"\bclaude-da(?!3?\b)[0-9]+\b")
        self.assertNotRegex(wk_code, r"(?<!-)\bclaude\s+-p\b")
        # Ensure general-mode sandbox unconditionally creates and masks $STATE/.build/workers (and alternate roots).
        gen_section = sb_txt.split("GEN_BWRAP_ARGS=(", 1)[1]
        self.assertIn('--tmpfs "$STATE/.build/workers"', gen_section)
        self.assertIn('for wroot in "$DEFAULT_STATE" "$WS"; do', gen_section)
        self.assertIn('mkdir -p "$STATE/.build/tmp" "$STATE/.build/dotnet" "$STATE/.build/workers"', sb_txt)
        for mask_pat in (
            "es_session_volume_2010_20261028.parquet",
            "mes_session_volume_2010_20261028.parquet",
            '2026-11-24-replication/_data/*_1min.csv',
            '_add_mask "$root/2026-12-08-per-future/data/bars/MNQ_m1.parquet"',
            'MARKET_DATA_ROOTS=("/mnt/data/market-data")',
            'MARKET_DATA_HUBS=("/mnt/data/market-data/local")',
            '"$md_root"/.env*',
            '"$md_root"/bundles/*/year=2026/*',
            '"$md_hub"/derived/mnq-context/holdout/*',
            '"$md_hub"/derived/qqq-orderflow-1m/*2026*',
            '"$md_hub"/thetadata-gdrive/*/*/*/year=2026/*',
            '"$md_hub"/futures/cme-1s/*/*20261028*',
            '"$md_hub"/futures/databento/*20261028*',
            '"$md_hub"/futures/databento/*/*20261028*',
            '"$md_hub"/futures/ninjatrader-1m/bars/*_m1.parquet',
        ):
            self.assertIn(mask_pat, sb_txt)
        self.assertIn("ALLOW_HIGH_LOAD=1", wk_txt)
        self.assertIn("--strict-load", wk_txt)
        self.assertIn("CLAUDE_HOME", wk_txt)
        self.assertIn("CLAUDE_DA_HOME", wk_txt)
        self.assertIn("CLAUDE_DA3_HOME", wk_txt)
        self.assertIn('"$CLAUDE_BIN" -p', wk_txt)
        self.assertIn('"${AGY_HOME:-}"', sb_txt)
        self.assertIn("HARNESS_AGENT_MIN_MEM_GIB", sb_txt)
        self.assertIn("HARNESS_AGENT_CONCURRENCY", sb_txt)
        self.assertIn("DEV_TRAIN_PRIORS.md", sb_txt)
        self.assertIn("(( DEV_TRAIN == 0 )) && _RO_SUBS+=(README.md)", sb_txt)
        self.assertIn('AGENT_RUNNER="auto"', wk_txt)
        self.assertIn("agy-neon-xhigh", wk_txt)
        self.assertIn("--no-server", wk_txt)
        self.assertIn("_is_sandbox_admission_refusal", wk_txt)

    def test_worker_cli_slots_runners_and_mem_validation_portable(self):
        import shutil
        ws = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as td:
            mini_ws = Path(td) / "mini_ws"
            (mini_ws / "scripts").mkdir(parents=True)
            (mini_ws / "src").symlink_to(ws / "src")
            (mini_ws / "packs").mkdir()
            (mini_ws / "packs/example_orb").symlink_to(ws / "packs/example_orb")
            worker = shutil.copy2(ws / "scripts/run_phase1_worker.sh", mini_ws / "scripts")
            state = Path(td) / "state"
            state.mkdir()
            env = {**os.environ, "HARNESS_STATE": str(state)}

            claim = ["--mechanism", "fixture", "--params-json", json.dumps({"inputs": ["close"], "components": ["fixture"]})]
            previous = mini_ws / "packs/old/reports/study_report.md"
            previous.parent.mkdir(parents=True)
            previous.write_text("existing study")
            refused = subprocess.run(
                [worker, "--slot", "1", "--pack", "old", "--dev-train", *claim,
                 "--out", previous.relative_to(mini_ws)], cwd=mini_ws, env=env, capture_output=True, text=True)
            self.assertIn("Clean discovery", refused.stderr)
            self.assertEqual(previous.read_text(), "existing study")
            role_checks = [
                ("1", "DEEPER"), ("2", "DEEPER"), ("3", "DEEPER"), ("4", "DEEPER"),
                ("5", "ADJACENT"), ("6", "ADJACENT"), ("7", "ADJACENT"), ("8", "ADJACENT"),
                ("9", "DIFFERENT"), ("10", "DIFFERENT"),
                ("12", "DEEPER"), ("15", "DEEPER"), ("16", "ADJACENT"), ("19", "ADJACENT"),
                ("20", "DIFFERENT"), ("21", "DIFFERENT"), ("111", "DIFFERENT"),
            ]
            pack_name = "tmp_slot_role_portable"
            for slot_val, exp_role in role_checks:
                for argv in (
                    [worker, "--slot", slot_val, "--pack", pack_name, "--runner", "agy-neon-xhigh", "--min-mem-gib", "12", "--dry-run"],
                    [worker, f"--slot={slot_val}", f"--pack={pack_name}", "--runner=agy-neon-xhigh", "--min-mem-gib=12", "--dry-run"],
                ):
                    r = subprocess.run(argv, env=env, capture_output=True, text=True, check=True)
                    self.assertIn(f"slot={slot_val} role={exp_role}", r.stdout)
                    self.assertIn("runner=harness.prop_bridge.run_prop_study", r.stdout)
                    self.assertIn("agent_runner=agy-neon-xhigh", r.stdout)
            for conc, mode_tag in (("1", "FLAGSHIP_DEEP_1X"), ("5", "ORTHOGONAL_PILLAR_WAVE_5X"), ("10", "FAST_SCOUT_SWARM_10X")):
                for runner_name in ("claude", "claude-da"):
                    r = subprocess.run(
                        [worker, "--slot", "1", "--pack", pack_name, "--runner", runner_name,
                         "--dev-train", *claim, "--concurrency", conc, "--dry-run"],
                        env=env, capture_output=True, text=True,
                    )
                    self.assertEqual(r.returncode, 0, r.stderr)
                    self.assertIn(f"agent_runner={runner_name} dev_train=1 concurrency={conc}", r.stdout)

            # Invalid CLI arguments must exit 2 before creating pack directories or touching HARNESS_STATE.
            invalid_pack = "tmp_invalid_arg_no_state"
            invalid_pack_dir = mini_ws / "packs" / invalid_pack
            invalid_state = Path(td) / "untouched_state"
            invalid_state.mkdir()
            inv_env = {**os.environ, "HARNESS_STATE": str(invalid_state)}
            bad_cases = [
                (["--slot", "11", "--pack", invalid_pack, "--dry-run"], "reserved for continuous Forensic"),
                (["--slot", "0", "--pack", invalid_pack, "--dry-run"], "--slot must be"),
                (["--slot", "112", "--pack", invalid_pack, "--dry-run"], "--slot must be"),
                (["--slot", "12", "--pack", invalid_pack, "--runner", "bogus", "--dry-run"], "--runner must be"),
                (["--slot", "12", "--pack", invalid_pack, "--runner=", "--dry-run"], "--runner requires"),
                (["--slot", "12", "--pack", invalid_pack, "--runner"], "--runner requires"),
                (["--slot", "12", "--pack", invalid_pack, "--min-mem-gib", "0", "--dry-run"], "positive finite"),
                (["--slot", "12", "--pack", invalid_pack, "--min-mem-gib=-4", "--dry-run"], "positive finite"),
                (["--slot", "12", "--pack", invalid_pack, "--min-mem-gib=nan", "--dry-run"], "positive finite"),
                (["--slot", "12", "--pack", invalid_pack, "--min-mem-gib=abc", "--dry-run"], "positive finite"),
                (["--slot", "12", "--pack", invalid_pack, "--min-mem-gib=", "--dry-run"], "--min-mem-gib requires"),
                (["--slot", "12", "--pack", invalid_pack, "--study-script", "run.py", "--runner", "agy-neon-xhigh", "--dry-run"], "cannot be set with --study-script"),
                (["--slot", "12", "--pack", invalid_pack, "--study-script", "", "--runner", "agy-neon-xhigh", "--dry-run"], "--study-script requires"),
                (["--slot", "12", "--pack", invalid_pack, "--study-script=", "--dry-run"], "--study-script requires"),
                (["--slot", "12", "--pack", invalid_pack, "--study-script"], "--study-script requires"),
                (["--slot", "12", "--pack", invalid_pack, "--study-script", "missing.py", "--mechanism", "m", "--dry-run"], "missing study script"),
                (["--slot", "12", "--pack", invalid_pack, "--mechanism", "--dry-run"], "--mechanism requires"),
                (["--slot", "12", "--pack", invalid_pack, "--prompt-file=missing.md", "--dry-run"], "missing prompt file"),
                (["--slot", "12", "--pack", "example_orb", "--study-script", "strategy.py", "--mechanism", "m", "--max-ruin", "5", "--dry-run"], "--max-ruin must be"),
                (["--slot", "12", "--pack", "example_orb", "--study-script", "strategy.py", "--mechanism", "m", "--delta-min", "0", "--dry-run"], "--delta-min must be"),
                (["--slot", "12", "--pack", "example_orb", "--study-script", "strategy.py", "--mechanism", "m", "--max-outlay", "-1", "--dry-run"], "--max-outlay must be"),
                (["--slot", "12", "--pack", "example_orb", "--study-script", "strategy.py", "--mechanism", "   ", "--dry-run"], "--mechanism must not be blank"),
                (["--slot", "12", "--pack", "example_orb", "--phase", "phase2", "--dev-train", "--dry-run"], "--dev-train requires Stage-1"),
                (["--slot", "12", "--pack", "example_orb", "--study-script", "strategy.py", "--mechanism", "m", "--dev-train", "--dry-run"], "--dev-train requires Stage-1"),
                (["--slot", "12", "--pack", invalid_pack, "--dev-train"], "requires --mechanism"),
                (["--slot", "12", "--pack", invalid_pack, "--validate-frozen", "--pass1-only"], "frozen host evaluation"),
                (["--slot", "12", "--pack", invalid_pack, "--validate-frozen", *claim], "frozen host evaluation"),
                (["--slot", "12", "--pack", invalid_pack, "--validate-frozen", "--max-ruin=1"], "frozen host evaluation"),
                (["--slot", "12", "--pack", invalid_pack, "--unscored"], "requires --dev-train"),
                (["--slot", "12", "--pack", invalid_pack, "--concurrency", "0", "--dry-run"], "--concurrency must be"),
                (["--slot", "12", "--pack", invalid_pack, "--concurrency=-2", "--dry-run"], "--concurrency must be"),
                (["--slot", "12", "--pack", invalid_pack, "--concurrency", "abc", "--dry-run"], "--concurrency must be"),
                (["--slot", "12", "--pack", invalid_pack, "--concurrency=", "--dry-run"], "--concurrency requires"),
                (["--slot", "12", "--pack", invalid_pack, "--concurrency", "--dry-run"], "--concurrency requires"),
            ]
            for extra_args, needle in bad_cases:
                r = subprocess.run([worker, *extra_args], env=inv_env, capture_output=True, text=True)
                self.assertEqual(r.returncode, 2, (extra_args, r.stdout, r.stderr))
                self.assertIn(needle, r.stderr, (extra_args, r.stderr))
                self.assertFalse(invalid_pack_dir.exists(), f"Invalid args created pack dir: {extra_args}")
                self.assertEqual(list(invalid_state.iterdir()), [], f"Invalid args touched state: {extra_args}")

            # Portable sandbox-call-count fixture proving explicit runner dispatch and single-attempt refusal handling (2/42/46).
            sb_log = Path(td) / "sandbox_calls.log"
            (mini_ws / "scripts" / "sandbox.sh").write_text(
                "#!/usr/bin/env bash\n"
                "set -euo pipefail\n"
                "while [[ $# -gt 0 ]]; do\n"
                "    if [[ \"$1\" == '--' ]]; then shift; break; fi\n"
                "    shift\n"
                "done\n"
                f"echo \"CALL:$1\" >> '{sb_log}'\n"
                "if [[ -n \"${MOCK_SB_RC:-}\" ]]; then\n"
                "    printf '%s\\n' \"${MOCK_SB_ERR:-}\" >&2\n"
                "    exit \"$MOCK_SB_RC\"\n"
                "fi\n"
                "exec \"$@\"\n",
                encoding="utf-8",
            )
            (mini_ws / "scripts" / "sandbox.sh").chmod(0o700)

            mock_bin = Path(td) / "mock_bin"
            mock_bin.mkdir()
            (mock_bin / "claude").write_text(
                "#!/usr/bin/env bash\n"
                "rc=\"${MOCK_CLAUDE_DEF_RC:-0}\"\n"
                "[[ \"$rc\" -eq 0 ]] && echo 'MOCK_CLAUDE_OK'\n"
                "exit \"$rc\"\n",
                encoding="utf-8",
            )
            (mock_bin / "claude").chmod(0o700)
            (mock_bin / "claude-da3").write_text("#!/usr/bin/env bash\nexit \"${MOCK_CLAUDE_RC:-0}\"\n", encoding="utf-8")
            (mock_bin / "claude-da3").chmod(0o700)
            (mock_bin / "claude-da").write_text(
                "#!/usr/bin/env bash\n"
                "rc=\"${MOCK_CLAUDE_DA_RC:-0}\"\n"
                "[[ \"$rc\" -eq 0 ]] && echo 'MOCK_CLAUDE_DA_OK'\n"
                "exit \"$rc\"\n",
                encoding="utf-8",
            )
            (mock_bin / "claude-da").chmod(0o700)
            (mock_bin / "multicodex").write_text(
                "#!/usr/bin/env bash\n"
                "OUT=''\n"
                "while [[ $# -gt 0 ]]; do if [[ \"$1\" == '-o' ]]; then OUT=\"$2\"; shift 2; else shift; fi; done\n"
                "echo 'MOCK_MC_OK' > \"$OUT\"\n",
                encoding="utf-8",
            )
            (mock_bin / "multicodex").chmod(0o700)
            fake_home = Path(td) / "fake_home"
            (fake_home / ".claude").mkdir(parents=True)
            (fake_home / ".claude" / ".credentials.json").write_text("{}", encoding="utf-8")
            (fake_home / ".claude-da3").mkdir(parents=True)
            (fake_home / ".claude-da3" / ".credentials.json").write_text("{}", encoding="utf-8")
            (fake_home / ".claude-da").mkdir(parents=True)
            (fake_home / ".claude-da" / ".credentials.json").write_text("{}", encoding="utf-8")
            (fake_home / ".codex").mkdir(parents=True)
            (fake_home / ".codex" / "auth.json").write_text("{}", encoding="utf-8")
            (fake_home / "multicodex").mkdir(parents=True)
            (fake_home / "multicodex" / "config.json").write_text('{"profiles":{}}', encoding="utf-8")

            mini_state = Path(td) / "mini_state"
            mini_state.mkdir()
            mini_prompt = Path(td) / "p.md"
            mini_prompt.write_text("hello\n", encoding="utf-8")
            mini_out = Path(td) / "out.md"
            mini_env = {
                **os.environ,
                "HOME": str(fake_home),
                "PYTHONUSERBASE": str(Path.home() / ".local"),
                "HARNESS_STATE": str(mini_state),
                "PATH": f"{mock_bin}:{os.environ.get('PATH', '/usr/bin:/bin')}",
            }

            # Confirmed sandbox refusals 2, 42, 46 invoke sandbox.sh once with zero failover attempt.
            for rc_val, err_msg in (
                (2, "ERROR: HARNESS_MIN_MEM_AVAIL_GIB must be a positive finite float (got 'bad')"),
                (42, "BLOCKED_DISK_HEADROOM: free=1.00 GiB < 10.00 GiB"),
                (46, "BLOCKED_MEMORY_HEADROOM: MemAvailable=4.00 GiB < 12.00 GiB"),
            ):
                sb_log.unlink(missing_ok=True)
                mini_out.write_text("STALE", encoding="utf-8")
                r = subprocess.run(
                    [worker, "--slot", "5", "--pack", "mock_pack", "--runner", "auto",
                     "--prompt-file", str(mini_prompt), "--out", str(mini_out)],
                    env={**mini_env, "MOCK_SB_RC": str(rc_val), "MOCK_SB_ERR": err_msg},
                    capture_output=True, text=True,
                )
                self.assertEqual(r.returncode, rc_val, (rc_val, r.stdout, r.stderr))
                self.assertEqual(sb_log.read_text().splitlines(), ["CALL:claude-da3"])
                self.assertFalse(mini_out.exists())

            # Explicit --runner claude-da3 / claude-da never fail over; --runner multicodex skips claude; --runner auto fails over claude-da3 -> multicodex.
            sb_log.unlink(missing_ok=True)
            r_c_only = subprocess.run(
                [worker, "--slot", "5", "--pack", "mock_pack", "--runner", "claude-da3",
                 "--prompt-file", str(mini_prompt), "--out", str(mini_out)],
                env={**mini_env, "MOCK_CLAUDE_RC": "2"}, capture_output=True, text=True,
            )
            self.assertNotEqual(r_c_only.returncode, 0)
            self.assertEqual(sb_log.read_text().splitlines(), ["CALL:claude-da3"])

            sb_log.unlink(missing_ok=True)
            r_def_ok = subprocess.run(
                [worker, "--slot", "5", "--pack", "mock_pack", "--runner", "claude", "--dev-train", *claim,
                 "--prompt-file", str(mini_prompt), "--out", str(mini_out)],
                env=mini_env, capture_output=True, text=True, check=True,
            )
            self.assertIn("runner=claude:opus-5.6-max", r_def_ok.stdout)
            self.assertEqual(sb_log.read_text().splitlines(), ["CALL:claude"])

            sb_log.unlink(missing_ok=True)
            r_def_fail = subprocess.run(
                [worker, "--slot", "5", "--pack", "mock_pack", "--runner", "claude",
                 "--prompt-file", str(mini_prompt), "--out", str(mini_out)],
                env={**mini_env, "MOCK_CLAUDE_DEF_RC": "2"}, capture_output=True, text=True,
            )
            self.assertNotEqual(r_def_fail.returncode, 0)
            self.assertEqual(sb_log.read_text().splitlines(), ["CALL:claude"])

            sb_log.unlink(missing_ok=True)
            r_da_ok = subprocess.run(
                [worker, "--slot", "5", "--pack", "mock_pack", "--runner", "claude-da", "--dev-train", *claim,
                 "--prompt-file", str(mini_prompt), "--out", str(mini_out)],
                env=mini_env, capture_output=True, text=True, check=True,
            )
            self.assertIn("runner=claude-da:opus-5.6-max", r_da_ok.stdout)
            self.assertEqual(sb_log.read_text().splitlines(), ["CALL:claude-da"])

            sb_log.unlink(missing_ok=True)
            r_da_fail = subprocess.run(
                [worker, "--slot", "5", "--pack", "mock_pack", "--runner", "claude-da",
                 "--prompt-file", str(mini_prompt), "--out", str(mini_out)],
                env={**mini_env, "MOCK_CLAUDE_DA_RC": "2"}, capture_output=True, text=True,
            )
            self.assertNotEqual(r_da_fail.returncode, 0)
            self.assertEqual(sb_log.read_text().splitlines(), ["CALL:claude-da"])

            sb_log.unlink(missing_ok=True)
            r_mc_only = subprocess.run(
                [worker, "--slot", "5", "--pack", "mock_pack", "--runner", "multicodex",
                 "--prompt-file", str(mini_prompt), "--out", str(mini_out)],
                env=mini_env, capture_output=True, text=True, check=True,
            )
            self.assertIn("runner=multicodex:astra-6.3-ultra", r_mc_only.stdout)
            self.assertEqual(sb_log.read_text().splitlines(), ["CALL:multicodex"])

            sb_log.unlink(missing_ok=True)
            r_auto = subprocess.run(
                [worker, "--slot", "5", "--pack", "mock_pack", "--runner", "auto",
                 "--prompt-file", str(mini_prompt), "--out", str(mini_out)],
                env={**mini_env, "MOCK_CLAUDE_RC": "2"}, capture_output=True, text=True, check=True,
            )
            self.assertIn("runner=multicodex:astra-6.3-ultra", r_auto.stdout)
            self.assertEqual(sb_log.read_text().splitlines(), ["CALL:claude-da3", "CALL:multicodex"])

            sb_log.unlink()
            spent = subprocess.run(
                [worker, "--slot", "5", "--pack", "mock_pack", "--dev-train", *claim,
                 "--prompt-file", str(mini_prompt), "--out", str(mini_out)],
                env={**mini_env, "MOCK_CLAUDE_RC": "2"}, capture_output=True, text=True,
            )
            self.assertEqual(spent.returncode, 2)
            self.assertEqual(sb_log.read_text().splitlines(), ["CALL:claude-da3"])


class TestDeploymentValidation(DeploymentPricingCases, unittest.TestCase):
    def _record_checkout(self, *files, parent=None):
        repo = studies.ROOT.parent
        history = bytearray(b"commit refs/heads/fixture\ncommitter Test <test@local> 1 +0000\ndata 4\ntest\n")
        if parent:
            history.extend(f"from {parent}\n".encode())
        for path in files:
            raw = path.read_bytes()
            history.extend(f"M 100644 inline {path.relative_to(repo)}\ndata {len(raw)}\n".encode() + raw + b"\n")
        subprocess.run(["git", "-C", repo, "fast-import", "--quiet"], input=history + b"\n", check=True)
        subprocess.run(["git", "-C", repo, "read-tree", "HEAD"], check=True)
        self.assertEqual(subprocess.check_output(["git", "-C", repo, "status", "--porcelain"]), b"")
        return studies.code_version()

    def _promoted_pack(self, state, reg):
        from harness import datasets, phase1_frontier, private_exam
        from test_private_exam import NATIVE_STRATEGY, make_synthetic_feeds, write_registration, _pins

        u, n = make_synthetic_feeds(state / "data", native=True, rally=50)
        self.enterContext(mock.patch.multiple(data, STATE_ROOT=state, UNADJ_DEV=u, NT_BACKADJ_DEV=n))
        root = state / "repo/research-harness"
        self.enterContext(mock.patch.object(studies, "ROOT", root))
        (root / "src").mkdir(parents=True)
        subprocess.run(["git", "-C", root.parent, "init", "-q", "-b", "fixture"], check=True)
        simulator = root / "src/sim.py"
        simulator.write_text("VERSION = 1\n")
        revision = self._record_checkout(simulator)
        hashes = datasets.verified_exam_hashes()
        pack = root / "packs/deployment_case"
        (pack / "ledger").mkdir(parents=True)
        source = NATIVE_STRATEGY.replace("40, 80, 915", "40, 160, 915").replace(
            '{"native": {"target": 60}}', '{"native": {"target": 60}, "near": {"target": 59}}')
        (pack / "strategy.py").write_text(source)
        strategy = hashlib.sha256(source.encode()).hexdigest()
        mod = private_exam.load_strategy_bytes(pack, strategy)
        grid = mod.PARAM_GRID
        config = lucid_bridge.execution_config(mod.generate_events)
        ledger = stats.TrialLedger(pack / "ledger/trials.jsonl")
        ledger.seed_prior_trials(registry.PRIOR_MNQ_TRIALS)
        mechanism = "synthetic deployment"
        admission = dict(pack=pack.name, strategy_sha256=strategy, code_version=revision, mode=mod.MODE,
                         eval_mode=mod.EVAL_MODE, execution_config=config, param_grid=grid,
                         mechanism=mechanism, solvency_all_ok=True, zero_cross_account_hedging=True,
                         plateau_evidence={}, ledger=phase1_frontier.ledger_snapshot(pack))
        (pack / "DEV_ADMISSION_RECEIPT.json").write_text(json.dumps(admission))
        write_registration(pack)
        sha = self._record_checkout(*(p for p in pack.rglob("*") if p.is_file()), parent=revision)
        self.assertEqual(studies._deployment_checkout(pack, sha), sha)
        pins = _pins(pack)
        with mock.patch.dict(os.environ, HARNESS_PRIVATE_EXAM="1"):
            batch = private_exam.freeze_exam_batch({pack.name: pins["registration_sha256"]})
            for reproduce in (False, True):
                identity = dict(pack_id=pack.name, **pins, is_reproduction=reproduce,
                                strategy_sha256=strategy, execution_config=config)
                with private_exam._locked_exam_ledger() as (_, append):
                    start = append("EXAM_START", **identity, measured_cost_sha256="b" * 64,
                                   code_version=revision, dataset_hashes=hashes)
                with private_exam._locked_exam_ledger() as (_, append):
                    passing = dict(verdict="EXAM_PASS", marks={"solvent": True},
                                   bh_vs_inc={"p_raw": .001}, bh_vs_zero={"p_raw": .001})
                    append("EXAM_COMPLETE", **identity, start_seq=start["seq"], arms=dict.fromkeys(grid, passing),
                           arm_verdicts=dict.fromkeys(grid, "EXAM_PASS"))
                if not reproduce:
                    private_exam.grade_exam_batch(batch)
        design = lucid_bridge.build_phase1_reservation_payload(
            grid, list(grid), pack_dir=pack, mechanism_key=mechanism, delta_min=500., max_ruin_prob=.0002,
            max_outlay=5000., outlay_budget=2500., **pins)
        reservation = reg.reserve(mechanism, design, pack_id=pack.name, code_version=sha,
                                  pack_ledger_path=ledger.path, dataset_hashes=hashes, **design["thresholds"])
        rid = reservation["reservation_id"]
        params = dict(reservation_id=rid, params_hash=reservation["params_hash"], design=design, dataset_hashes=hashes)
        tid = ledger.preregister("candidate", "native", params, registry.params_digest(hashes), sha)
        reg.bind_trials(rid, ledger.path, [tid])
        ledger.complete(tid, {"zero_cross_account_hedging": True}, stats.CHANGE)
        reg.complete(rid, "COMPLETED", {}, ledger_head=ledger.verify_chain())
        return pack, reservation

    def _publish_candidate(self, folder, publication):
        from datetime import date
        from types import SimpleNamespace
        from test_private_exam import _synthetic_exam_grid

        repo = Path(__file__).resolve().parents[2]
        telemetry = repo.parent / "ats-strategies-backtests/2026-12-14-fast-pass/bot/impl_telemetry"
        if not telemetry.is_dir():
            telemetry = repo / "FastEval50K-FastFunded50K/tools/impl_telemetry"
        with mock.patch.object(sys, "path", [str(telemetry), *sys.path]):
            import drift_audit as audit

        self.enterContext(mock.patch.dict(os.environ, ATS_DEPLOYMENT_DIR=str(folder),
                                          ATS_RESEARCH_HARNESS_DIR=str(studies.ROOT)))
        deployment = audit._deployment("broker_sim")
        grid = _synthetic_exam_grid("deployment", start="2026-07-01", n_days=161, incumbent_trend=True)
        grid.H[:, 1110] = grid.C[:, 1110] = 16160.
        dates = [date.fromisoformat(d) for d in grid.dates]
        twin = SimpleNamespace(days=dates, last=grid.session_end, index={d: i for i, d in enumerate(dates)},
                               data={k: getattr(grid, k) for k in ("days", "O", "H", "L", "C", "V", "ref")})
        _, stock = lucid_bridge.build_events(grid)
        self.assertEqual(list(stock[-2:, 2]), [2, 3])

        def trade(day, slot, time, price, stop, target):
            return dict(status="PHANTOM_SIGNAL" if slot == "GEN_4" else "MATCHED", settlement="CONFIRMED",
                        tradingMode=deployment.mode, deploymentId=[deployment.digest[:32], deployment.digest[32:]],
                        build="v48", slot=slot, side="LONG", liveEntryTime=f"{day}T{time}:00.500-06:00",
                        liveExitTime=f"{day}T{time}:30-06:00", liveAvgEntry=price + .25,
                        liveStopTicks=stop, liveTargetTicks=target, liveQty=1, liveQtyRequested=1,
                        liveActualFeeUSD=1., liveNetModeledUSD=0., liveNetActualUSD=1., exitSlipTicks=1.,
                        **dict.fromkeys(audit.MISMATCHES, slot == "VBreak2"))

        sessions = []
        for day in grid.dates[-15:]:
            generic = trade(day, "GEN_4", "08:00", 16000., 40, 160)
            generic.update(liveExitReason="FPX", liveExitTime=f"{day}T08:15:00-06:00",
                           liveAvgExit=15999.75, liveExpectedExit=15999.75, exitSlipTicks=0.)
            sessions.append(dict(tradingDate=day, bot="FastEval50K", alias="fixture", firm="lucid",
                                 twin_audited=True, start=dict(confirmedProfit=0., floorRel=-2000.),
                                 trades=[generic, trade(day, "VORB", "09:00", 16008., 40, 60),
                                         trade(day, "VBreak2", "11:30", 16000., 177, 457)]))
        audit._candidate_entries(twin, sessions, deployment)
        doc = dict(sessions=sessions, bars=dict(last_complete_session="2027-02-26", through="2027-02-26T16:00"))
        generic, native, dropped = sessions[0]["trades"]
        self.assertEqual(generic["candidateEntry"]["slot"], "GEN_4")
        self.assertEqual(generic["candidateEntry"]["exitVsExpectedTicks"], 1.)
        self.assertEqual(native["candidateEntry"]["target"], 60)
        self.assertNotIn("candidateEntry", dropped)
        for field, value in (("liveTargetTicks", 13), ("liveStopTicks", 10), ("side", "SHORT"),
                             ("liveQtyRequested", 2), ("slot", "VBreak2")):
            with self.subTest(field=field), mock.patch.dict(native, {field: value}):
                self.assertEqual(audit._deployment_progress(sessions, "broker_sim")["qualified"], 29)
        with mock.patch.dict(sessions[0], bot="FastFunded50K"):
            self.assertEqual(audit._deployment_progress(sessions, "broker_sim")["qualified"], 28)
        self.assertEqual(audit._deployment_progress(sessions, "broker_sim")["qualified"], 30)
        doc = json.loads(audit.store.canonical(audit.schema.sanitize_obj(audit.rounded(doc))))
        with mock.patch.object(audit.subprocess, "run") as hook:
            session = audit._current_bar_session(doc["bars"], publication.date())
            status = audit._publish_mode(doc, folder, folder.parent / "inputs", deployment, publication, session)
        self.assertEqual(status, "published_validation_queued")
        hook.assert_called_once()
        return hook.call_args.args[0][-1]

    def test_registered_replay(self):
        from datetime import datetime, timedelta, timezone
        from harness import phase1_frontier, private_exam
        from test_tbbo import synthetic_deployment_receipt, synthetic_deployment_physics

        state = Path(self.enterContext(tempfile.TemporaryDirectory()))
        (state / "inputs").mkdir()
        self.enterContext(mock.patch.dict(os.environ, HARNESS_STATE=str(state), HARNESS_PHASE="phase1"))
        now = datetime(2026, 12, 6, 18, tzinfo=timezone.utc)
        for module in (stats, registry):
            self.enterContext(mock.patch.object(module, "datetime", wraps=datetime)).now.return_value = now
        reg = registry.Phase1Registry()
        pack, reservation = self._promoted_pack(state, reg)
        design = reservation["params"]
        sha = reservation["code_version"]
        arm = "native"
        exam_log = private_exam.default_exam_ledger_path()
        before = exam_log.read_bytes()
        reproduction = private_exam.verify_private_exam_chain()
        ledger = stats.TrialLedger(pack / "ledger/trials.jsonl")
        veto = ledger.preregister("single-veto", arm, {}, "fixture", sha)
        reg.unlock_holdout(owner_approval_token="fixture-only", pack_id=pack.name, candidate_sha=sha,
                           parity_receipts={f"gate_{k}": "PASS" for k in "abc"})
        ledger.complete(veto, {}, "PASS")
        promoted_head = ledger.verify_chain()
        with self.assertRaisesRegex(ValueError, "clean checkout"):
            studies._deployment_checkout(pack, sha)
        report = pack / "reports/study_report.md"
        report.parent.mkdir()
        report.write_text("Registered study\n")
        checkout = self._record_checkout(ledger.path, report, parent=sha)
        self.assertNotEqual(sha, checkout)
        self.assertEqual(studies.code_version(harness_only=True), design["harness_revision"])
        with self.assertRaisesRegex(ValueError, "checkout history"):
            studies._deployment_checkout(pack, "f" * 40)
        folder = state / "deployment"
        folder.mkdir()
        trial_log = stats.TrialLedger(folder / "trials.jsonl")
        snapshot = state / "inputs/execution_physics_broker_sim.json"
        promo = folder / "promotion_broker_sim.json"
        ready = folder / "ready_broker_sim.json"
        calibration = now + timedelta(days=24)
        publication = calibration + timedelta(days=60)
        calendar = load_calendar("cme_equity_index")
        days = pd.bdate_range(now + timedelta(days=2), periods=10, freq="C",
                              holidays=sorted(calendar.full_holidays)).strftime("%Y-%m-%d")
        matched = dict.fromkeys(days, "MATCHED")
        clock = self.enterContext(mock.patch.object(studies, "datetime", wraps=datetime))
        clock.now.return_value = publication
        self.enterContext(mock.patch.dict(os.environ, HARNESS_DEPLOYMENT_VALIDATION="1"))
        repeat = self.enterContext(mock.patch.object(private_exam, "run_private_exam", side_effect=AssertionError))
        unlock = self.enterContext(mock.patch.object(registry.Phase1Registry, "unlock_holdout", side_effect=AssertionError))

        def publish(*, tiers=("1-5",), checks=None, dry=matched, repro=reproduction, **changes):
            receipt = synthetic_deployment_receipt(**({
                "candidate_commit": sha, "registration_sha256": design["registration_sha256"],
                "pack_id": pack.name, "strategy_sha256": design["strategy_sha256"],
                "mode": design["arms"]["mode"], "eval_mode": design["eval_mode"],
                "locked_params": design["arms"]["param_grid"][arm], "execution_config": design["execution_config"],
                "frozen_utc": now.isoformat(), "calibration_start_utc": calibration.isoformat(),
            } | changes))
            (folder / "deployment_broker_sim.json").write_bytes(receipt)
            doc = synthetic_deployment_physics(receipt, tiers=tiers, fee=1., entry=0.2, exit_ticks=0.2)
            snapshot.write_text(json.dumps(doc))
            digest = hashlib.sha256(snapshot.read_bytes()).hexdigest()
            proof = dict(deployment_id=doc["deployment_id"], reservation_id=reservation["reservation_id"],
                         arm=arm, reproduction_sha256=repro, holdout_trial_id=veto,
                         checks=dict.fromkeys(("mode_verification", "gate_d", "forward_test", "local_checks",
                                               "hosted_checks"), "PASS") if checks is None else checks,
                         review_families={"one": "PASS", "two": "PASS"}, dry_sessions=dry)
            promo.write_text(json.dumps(proof))
            ready.write_text(json.dumps(dict(deployment_id=doc["deployment_id"], deployment_mode="broker_sim",
                                             published_utc=publication.isoformat(), snapshot_sha256=digest,
                                             evidence_session="2027-02-26")))
            return digest

        def invoke(digest):
            return studies.run_deployment_cost_rescore("broker_sim", digest)

        for changes in ({"dry": dict(list(matched.items())[1:])}, {"checks": {}}, {"registration_sha256": "0" * 64},
                        {"repro": design["exam_sha256"]}, {"dry": {**matched, "2026-12-25": "MATCHED"}},
                        {"locked_params": {}}, {"execution_config": {"max_fills_per_day": 0}},
                        {"pack_id": "other"}, {"strategy_sha256": "0" * 64},
                        {"mode": "standalone"}, {"eval_mode": "incumbent_v48"},
                        {"candidate_commit": "f" * 40}, {"deployment_mode": "real_money"}, {"tiers": ()}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                invoke(publish(**changes))
        digest = publish()
        with self.assertRaises(ValueError):
            invoke("0" * 64)
        with mock.patch.dict(os.environ, HARNESS_PRIVATE_EXAM="1"), self.assertRaises(PermissionError):
            invoke(digest)
        clock.now.return_value = publication + timedelta(days=1)
        with self.assertRaisesRegex(ValueError, "Stale"):
            invoke(digest)
        clock.now.return_value = publication
        evidence = json.loads(ready.read_bytes())
        for date_value in ("2024-01-02", None):
            ready.write_text(json.dumps(dict(evidence, evidence_session=date_value)))
            with self.assertRaisesRegex(ValueError, "Stale"):
                invoke(digest)
        ready.write_text(json.dumps(evidence))
        snapshot.write_bytes(snapshot.read_bytes() + b" ")
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            invoke(digest)
        self.assertFalse(trial_log.path.exists())

        if os.getenv("PHASE1_HOST_TEST") == "1":
            digest = self._publish_candidate(folder, publication)
            measurements = json.loads(snapshot.read_bytes())
            self.assertEqual(measurements["slot_strata"]["VORB"]["distinct_signals"], 15)
            self.assertEqual(measurements["slot_strata"]["VBreak2"]["distinct_signals"], 0)
            self.assertEqual(measurements["leg_slippage_ticks"]["exit"]["mean"], 1.)
            self.assertNotIn("GEN_4", str(measurements))
        else:
            # The hosted harness checkout excludes the telemetry suite.
            digest = publish()
        result = invoke(digest)
        recorded = json.loads((folder / f"decision_{digest}.json").read_bytes())
        self.assertEqual(recorded, result)
        self.assertEqual(result["verdict"], stats.CHANGE)
        self.assertEqual(result["validated_max_units_per_slot"], 1)
        rows = studies.ledger_rows(trial_log)
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[0]["n_trials"], 113_231)
        self.assertEqual(rows[1]["git_sha"], checkout)
        self.assertEqual(rows[1]["params"]["binding"]["candidate_commit"], sha)
        self.assertEqual(rows[1]["params"]["binding"]["profile"],
                         dict(rt_fee=1., entry_ticks={"1-5": 1}, exit_ticks=1))
        self.assertEqual(rows[1]["params"]["study_s"], reservation["study_s"] + 1)
        self.assertEqual(rows[2]["entry_hash"], result["ledger_head"])
        self.assertEqual(len(rows[2]["metrics"]["primary_base"]), 4)
        report.write_text(report.read_text() + "Reviewed\n")
        checkout = self._record_checkout(report, parent=checkout)
        self.assertEqual(invoke(digest), result)
        self.assertEqual(studies.ledger_rows(trial_log), rows)
        registry_rows = reg._rows()
        self.assertEqual(registry_rows[-1]["event"], "COMPLETE")
        with mock.patch.object(registry.Phase1Registry, "_rows", return_value=registry_rows[:-1]):
            with self.assertRaisesRegex(ValueError, "terminal deployment reservation"):
                invoke(digest)
        missing = publish(tiers=("6-19",))
        with self.assertRaises(ValueError):
            invoke(missing)
        failed = invoke(missing)
        self.assertEqual(failed["verdict"], "FAILED")
        self.assertEqual(failed["validated_max_units_per_slot"], 0)
        self.assertEqual(json.loads((folder / f"decision_{missing}.json").read_bytes()), failed)
        rows = studies.ledger_rows(trial_log)
        self.assertEqual([r["status"] for r in rows[1:]],
                         ["PRE_REGISTERED", "COMPLETED", "PRE_REGISTERED", "FAILED"])
        self.assertEqual(phase1_frontier._snapshot(rows)["open"], 0)
        self.assertEqual(reg.status()["open_reservations"], [])
        self.assertEqual(reg.status()["holdout_used"], 1)
        self.assertEqual(ledger.verify_chain(), promoted_head)
        self.assertEqual(exam_log.read_bytes(), before)
        repeat.assert_not_called()
        unlock.assert_not_called()

        report.write_text("Rewritten study\n")
        checkout = self._record_checkout(report, parent=checkout)
        with self.assertRaisesRegex(ValueError, "append-only"):
            invoke(missing)
        for path in (pack / "reports/extra.py", pack / "strategy.py", pack / "REGISTRATION.sha256",
                     studies.ROOT / "src/sim.py", ledger.path):
            with self.subTest(path=path):
                previous = checkout
                path.write_text("changed\n")
                checkout = self._record_checkout(path, parent=previous)
                with self.assertRaises(ValueError):
                    studies._deployment_checkout(pack, previous)


class _PhaseStudyFixture:
    ARMS = {"near": {"stop": 40}, "far": {"stop": 60}}
    CASES = {"phase2": ("boxcar", "MNQ", 145.0, "FULL_DUAL_FEED"),
             "phase3": ("lucid", "MGC", 156.10, "PROVISIONAL_SINGLE_FEED")}
    WS = Path(__file__).resolve().parents[1]
    REGISTRIES = {
        "phase1": "phase1_lucid_mnq.jsonl",
        "phase2": "phase2_multi_firm.jsonl",
        "phase3": "phase3_multi_instrument.jsonl",
    }
    QUOTES = ("mnq_tbbo_windows_202601_05.parquet", "mnq_tbbo_boundaries_202601_05.parquet")

    @staticmethod
    def _digest(path):
        return hashlib.sha256(path.read_bytes()).hexdigest()

    @staticmethod
    def _tampered_payload(original):
        # Preserve both Parquet magic markers and the footer so the checksum check is reached.
        return original[:4] + bytes([original[4] ^ 1]) + original[5:]

    def _stage_synthetic_data(self, root):
        (root / "phase3").mkdir(parents=True)
        excluded = set(data.NT_CORRUPT)
        for cal_name in ("cme_equity_index", "cme_comex_metals"):
            cal = load_calendar(cal_name)
            excluded.update(cal.early_closes, cal.full_holidays)
        dates = []
        for year in (2023, 2025):
            days = pd.bdate_range(f"{year}-06-01", periods=95)
            dates.extend([day for day in days if str(day.date()) not in excluded][:80])
        self.assertEqual(len(dates), 160)
        closed = pd.DatetimeIndex(dates).repeat(1380) - pd.Timedelta(hours=7)
        minute = np.tile(np.arange(1, 1381), len(dates))
        closed += pd.to_timedelta(minute, unit="m")
        opened = closed.tz_localize("America/Chicago").tz_convert("UTC") - pd.Timedelta(minutes=1)
        hashes = {}
        for name, price in (
            ("mnq_unadj_dev_2019_20260731.parquet", 18000.0),
            ("mnq_nt_backadj_dev_2019_20260731.parquet", 18000.0),
            ("phase3/mes_nt_backadj_dev_2019_20260731.parquet", 4800.0),
            ("phase3/mes_unadj_dev_2025_20260731.parquet", 4800.0),
            ("phase3/mgc_nt_backadj_dev_2023_20260731.parquet", 2500.0),
        ):
            stamp = {"ts": opened} if "unadj" in name else {"time": closed}
            # One MNQ afternoon move triggers the incumbent after the flat morning test trades.
            close = np.where((minute == 1110) & name.startswith("mnq"), price - 0.5, price)
            bars = pd.DataFrame({**stamp, "open": price, "high": price + 1, "low": price - 1,
                                 "close": close, "volume": 100.0})
            if name.startswith("phase3/mes_unadj"):
                bars = bars.iloc[80 * 1380:]
            path = root / name
            bars.to_parquet(path, index=False)
            hashes[name] = self._digest(path)
            data._write_manifest_entry(path.parent / "MANIFEST.sha256", path.name, hashes[name])
        self._stage_quotes(root)
        return hashes

    def _stage_quotes(self, root):
        from test_tbbo import signals, windows
        entry = tbbo.ct_ns("2026-01-05", 960)
        windows((entry, "B", 100., 1, 99.75, 100., 5, 5)).to_parquet(root / self.QUOTES[0], index=False)
        signals(("2026-01-05", 1, entry, entry + tbbo.NS)).assign(dataset="unadj_dev").to_parquet(
            root / self.QUOTES[1], index=False)

    def _write_quote_handoff(self, ws, state):
        handoff = ws / "packs" / "mnq_fast50k" / "HANDOFF_TO_LIVE_OPS.md"
        handoff.parent.mkdir(parents=True)
        handoff.write_text("".join(f"{self._digest(state / 'data' / name)}  data/{name}\n" for name in self.QUOTES))

    def _design(self, phase, mechanism=None):
        firm, symbol, _, _ = self.CASES[phase]
        return dict(phase=phase, firm=firm, symbol=symbol, mechanism_key=mechanism or "hostflow_" + phase,
                    delta_min=500.0, max_ruin_prob=0.05, max_outlay=5000.0)

    def _payload(self, phase, mechanism=None):
        from harness.prop_bridge import build_prop_reservation_payload
        return build_prop_reservation_payload(self.ARMS, list(self.ARMS), **self._design(phase, mechanism))

    def _write_study(self, pack, phase):
        design = self._design(phase)
        (pack / "ledger").mkdir(parents=True)
        (pack / "reports").mkdir()
        (pack / "study.py").write_text(f"""
import os
from pathlib import Path
import numpy as np
from harness.prop_bridge import run_prop_study
def events(grid, instrument, params):
    return np.array([(d, 970, 1, 1, params['stop'], 80, 980) for d in range(len(grid.days))
                     if np.isfinite(grid.C[d, 970])], dtype=np.int64).reshape(-1, 7)
pack = Path(__file__).parent
run_prop_study('hostflow', None, events, {self.ARMS!r}, {list(self.ARMS)!r}, **{design!r},
               study_s=int(os.environ['HARNESS_STUDY_S']), ledger_path=pack / 'ledger/trials.jsonl',
               report_path=pack / 'reports/decision.md')
""")
        return self._payload(phase)

    def _assert_phase_outputs(self, pack, phase, reg, state, hashes):
        firm, symbol, fee, coverage = self.CASES[phase]
        self.assertEqual(reg.status()["open_reservations"], [])
        rows = [json.loads(line) for line in reg.path.read_text().splitlines()]
        self.assertEqual([r["event"] for r in rows], ["GENESIS", "RESERVE", "COMPLETE"])
        _, res, done = rows
        self.assertEqual((res["params"]["firm"], res["params"]["symbol"]), (firm, symbol))
        self.assertEqual(res["dataset_hashes"], {k: v for k, v in hashes.items()
                                                 if phase == "phase3" or k.startswith("mnq_")})
        self.assertEqual(res.get("quote_hashes", {}), {} if phase == "phase3" else
                         {name: self._digest(state / "data" / name) for name in self.QUOTES})
        self.assertEqual(res["reservation_id"], done["reservation_id"])
        ledger = stats.TrialLedger(pack / "ledger/trials.jsonl")
        self.assertEqual(done["ledger_head"], ledger.verify_chain())
        trials = [json.loads(line) for line in ledger.path.read_text().splitlines()]
        registered = [r for r in trials if r["status"] == "PRE_REGISTERED"]
        completed = [r for r in trials if r["status"] == "COMPLETED"]
        self.assertEqual({r["hypothesis_id"] for r in registered}, set(self.ARMS))
        self.assertEqual({r["trial_id"] for r in registered}, {r["trial_id"] for r in completed})
        for trial in registered:
            self.assertEqual(trial["git_sha"], res["code_version"])
            self.assertEqual(trial["params"]["design"], res["params"])
            self.assertEqual(trial["params"]["reservation_id"], res["reservation_id"])
            self.assertEqual(trial["params"]["dataset_hashes"], res["dataset_hashes"])
            self.assertEqual(trial["params"]["quote_hashes"], res.get("quote_hashes", {}))
        for trial in completed:
            self.assertEqual(trial["verdict"], "KEEP")
            self.assertEqual(trial["metrics"]["evidence_coverage"], coverage)
            self.assertFalse(trial["metrics"]["actionable_change"])
            means = [v for key, v in trial["metrics"].items() if key.endswith("/mean_yr")]
            self.assertEqual(len(means), 2)
            # No winning days: three failed canary evaluations plus twelve server bills.
            for mean in means:
                self.assertAlmostEqual(mean, -3 * fee - 12 * 50)
        report = (pack / "reports/decision.md").read_text()
        self.assertNotIn("NaN", report)
        for item in (f"Firm `{firm}`", f"Instrument `{symbol}`", "Statistical verdict `KEEP`",
                     f"Evidence coverage `{coverage}`", "Actionable change `False`", f"Ledger head `{done['ledger_head']}`"):
            self.assertIn(item, report)
        base = [line.split(" | ") for line in report.splitlines()
                if line.startswith("| primary | ") and " | base | " in line]
        for arm in self.ARMS:
            amounts = [float(row[5]) for row in base if row[4] == arm]
            self.assertEqual(len(amounts), 4)  # Two eras, each priced at both block lengths.
            for amount in amounts:
                self.assertAlmostEqual(amount, -3 * fee - 12 * 50)
        if phase == "phase3":
            for key, count in {"aligned_sessions": 160, "candidate_days": 160, "mnq_days": 150,
                               "overlap_days": 150}.items():
                self.assertRegex(report, rf'"{key}":\s*{count}\b')


class ReservedStudyTests(_PhaseStudyFixture, unittest.TestCase):
    def test_reserved_synthetic_files_to_report(self):
        import runpy
        from harness import datasets

        with tempfile.TemporaryDirectory() as td:
            ws, state = Path(td) / "checkout", Path(td) / "state"
            root = state / "data"
            hashes = self._stage_synthetic_data(root)
            self._write_quote_handoff(ws, state)
            stage_synthetic_archive(state)
            with mock.patch.multiple(data, STATE_ROOT=state, MNQ_PACK=ws / "packs/mnq_fast50k",
                                     UNADJ_DEV=root / data.UNADJ_DEV.name, NT_BACKADJ_DEV=root / data.NT_BACKADJ_DEV.name):
                for phase in self.CASES:
                    with self.subTest(phase=phase):
                        pack = ws / "packs" / phase
                        payload = self._write_study(pack, phase)
                        ledger = stats.TrialLedger(pack / "ledger/trials.jsonl")
                        reg = registry.Phase1Registry(state / "registry" / self.REGISTRIES[phase], phase=phase)
                        reservation = reg.reserve(payload["mechanism_key"], payload, pack_id=phase,
                                                  code_version="a" * 40, pack_ledger_path=ledger.path,
                                                  dataset_hashes=datasets.verified_dataset_hashes(phase),
                                                  quote_hashes=datasets.verified_quote_hashes(phase),
                                                  **payload["thresholds"])
                        rid = reservation["reservation_id"]
                        with mock.patch.dict(os.environ, HARNESS_STATE=str(state), HARNESS_PHASE=phase,
                                             HARNESS_RESERVATION_ID=rid, HARNESS_CODE_VERSION=reservation["code_version"],
                                             HARNESS_STUDY_S=str(reservation["study_s"])):
                            primary = root / payload["feeds"]["primary"]
                            original = primary.read_bytes()
                            primary.write_bytes(self._tampered_payload(original))
                            with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
                                runpy.run_path(str(pack / "study.py"))
                            self.assertFalse(ledger.path.exists())
                            primary.write_bytes(original)
                            runpy.run_path(str(pack / "study.py"))
                            with self.assertRaisesRegex(ValueError, "already used"):
                                runpy.run_path(str(pack / "study.py"))
                        reg.complete(rid, "COMPLETED", {}, ledger_head=ledger.verify_chain())
                        self._assert_phase_outputs(pack, phase, reg, state, hashes)


@unittest.skipUnless(os.environ.get("PHASE1_HOST_TEST") == "1", "Set PHASE1_HOST_TEST=1 for host bwrap integration proof")
class HostFlow(_PhaseStudyFixture, unittest.TestCase):
    """End-to-end host integration proof exercising real sandbox.sh, query_papers_ro, run_phase1_worker, and flock queue."""

    def test_phase1_isolation_to_admission(self):
        import shutil
        from harness import context, phase1_frontier
        from test_papers import stage_synthetic_papers
        from test_phase1_frontier import seed_synthetic
        from test_private_exam import HOST_STRATEGY, make_synthetic_feeds, write_registration

        root = Path(self.enterContext(tempfile.TemporaryDirectory(prefix="phase1_flow_")))
        ws, state = root / "checkout", root / "state"
        self.enterContext(mock.patch.dict(os.environ, HARNESS_STATE=str(state)))
        self.enterContext(mock.patch.object(data, "STATE_ROOT", state))
        u, n = make_synthetic_feeds(state / "data")
        self._stage_quotes(state / "data")
        self._prepare_checkout(ws, state)
        (ws / "tests").mkdir()
        for f in ("tests/test_private_exam.py", "tests/test_research_lab.py", "tests/test_tbbo.py", "PLAYBOOK.md",
                  "packs/DEV_TRAIN_PASS1_PRIORS.md", "packs/DEV_TRAIN_PRIORS.md"):
            shutil.copy2(self.WS / f, ws / f)
        data.extract_mnq_dev_train(u, n, state / "data/dev_train")
        daily = state / "data/dev_train/context/daily_context.parquet"
        daily.parent.mkdir()
        dates = data.load_unadj_train().dates
        pd.DataFrame({"date": dates, "eod_vixtlt": np.nan, "synthetic": np.arange(len(dates))}).to_parquet(daily)
        data._write_manifest_entry(daily.parent / "MANIFEST.sha256", daily.name, self._digest(daily))
        data.extract_mnq_pass1()
        context.extract_pass1_context()
        early, late = stage_synthetic_papers(root / "library", state / "inputs")
        publication = Path(self.enterContext(tempfile.TemporaryDirectory(dir="/var/tmp")))
        excluded = [str(base / name) for base in (state, ws, state / "synthetic_default", publication) for name in (
            "inputs/execution_physics.json", "inputs/execution_physics_broker_sim.json",
            "inputs/execution_physics_real_money.json", "deployment/deployment_broker_sim.json",
            "deployment/promotion_real_money.json", "deployment/ready_broker_sim.json",
            "deployment/decision_private.json", "deployment/trials.jsonl",
        )]
        for marker in map(Path, excluded):
            marker.parent.mkdir(parents=True, exist_ok=True)
            marker.write_text("excluded deployment evidence")
        history = seed_synthetic(root / "past")
        self.assertEqual(history["sr_f11_mechanism"]["status"], "PARTIAL/OPEN_TRIALS")
        self.assertEqual(history["sr_f11_mechanism"]["open"], 42)
        self.assertEqual(history["sr_f02_mechanism"]["preregistration"], "POST_HOC")
        self.assertEqual(history["sr_s49_mechanism"]["status"], "CLOSED")

        # The disposable checkout has no VCS metadata. Pin only its synthetic revision.
        git = root / "git"
        git.write_text('#!/bin/sh\ncase "$3" in log) echo ' + "a"*40 + ';; status) exit 0;; *) exit 2;; esac\n')
        git.chmod(0o700)
        scripts = ws / "scripts"
        sandbox = scripts / "sandbox.sh"
        sandbox.write_text(sandbox.read_text().replace(
            'DEFAULT_STATE="/mnt/data/ats-strategies-backtests/2026-12-22-research-harness"',
            f'DEFAULT_STATE="{state}/synthetic_default"'))
        launcher = scripts / "run_phase1_worker.sh"
        empty = root / "empty"
        empty.mkdir()
        env = {**os.environ, "PATH": f"{root}:{scripts}:{os.environ['PATH']}",
               "PYTHONPATH": f"{ws}/src:{ws}/tests", "HARNESS_AGENT_CONCURRENCY": "2",
               "ATS_EXECUTION_PHYSICS_DIR": str(publication / "inputs"),
               "ATS_EXECUTION_PHYSICS_OUT": str(publication / "inputs/execution_physics.json"),
               "ATS_DEPLOYMENT_DIR": str(publication / "deployment"),
               "ATS_RESEARCH_HARNESS_DIR": str(ws),
               "ACADEMIC_PAPERS_DB": str(root / "library/rag/academic.db"),
               "CODEX_HOME": str(empty), "MULTICODEX_HOME": str(empty), "MULTICODEX_DEFAULT_CODEX_HOME": str(empty)}
        prompt = root / "prompt"
        prompt.write_text("CUSTOM REQUEST")
        pack = ws / "packs/admitted"
        request = {"param_grid": {"a": {"stop": 40}}, "arms": ["a"], "mode": "standalone", "eval_mode": "same",
                   "kill_rule": "all_dev_gates", "settings": {}}
        strategy_source = HOST_STRATEGY + f"""
import os
from pathlib import Path
from harness import data
if os.environ.get('HARNESS_DEV_TRAIN') == '1' or os.environ.get('HARNESS_PRIVATE_EXAM') == '1':
    for marker in {excluded!r}:
        assert not Path(marker).exists(), marker
if os.environ.get('HARNESS_DEV_TRAIN') == '1':
    assert os.statvfs(__file__).f_flag & os.ST_RDONLY
    assert not (data.STATE_ROOT / 'inputs/post2023_archive_fixtures.json').exists()
    assert not data.UNADJ_DEV.exists() and not data.NT_BACKADJ_DEV.exists()
    if os.environ['HARNESS_PASS1_ONLY'] == '0':
        assert (data.ROOT / 'packs/DEV_TRAIN_PRIORS.md').is_file()
        assert not (data.ROOT / 'packs/DEV_TRAIN_PASS1_PRIORS.md').exists()
        assert not data.UNADJ_PASS1.exists() and not data.NT_BACKADJ_PASS1.exists()
        assert max(data.load_unadj_train().dates).startswith('2023')
        assert max(data.load_nt_backadj_train().dates).startswith('2023')
        assert Path(os.environ['ACADEMIC_PAPERS_DB']).name == 'academic_pre2024.db'
        assert not (data.STATE_ROOT / 'inputs/academic_pre2022.db').exists()
"""
        runner = scripts / "multicodex"
        runner.write_text(f"""#!/usr/bin/env python3
import json, os, subprocess, sys
from pathlib import Path
from harness import context, data, lucid_bridge, registry, research_lab, stats, studies, tbbo
prompt = sys.stdin.read()
assert prompt.startswith('# Phase 1 research contract') and prompt.endswith('CUSTOM REQUEST')
assert 'DEV_TRAIN_PASS1_PRIORS.md' in prompt and 'DEV_TRAIN_PRIORS.md' not in prompt
assert (data.ROOT / 'packs/DEV_TRAIN_PASS1_PRIORS.md').is_file()
assert not (data.ROOT / 'packs/DEV_TRAIN_PRIORS.md').exists()
assert not (data.STATE_ROOT / 'data/dev_train').exists()
for marker in {excluded!r}:
    assert not Path(marker).exists(), marker
assert not (data.STATE_ROOT / 'registry/phase1_lucid_mnq.jsonl').exists()
assert not (data.STATE_ROOT / 'registry/phase1_frontier.jsonl').exists()
assert Path(os.environ['ACADEMIC_PAPERS_DB']) == Path({str(early)!r})
assert not Path({str(late)!r}).exists()
assert not Path({env["ACADEMIC_PAPERS_DB"]!r}).is_file()
assert not Path(tbbo.__file__).with_name('_post2023_archive_fixtures.json').exists()
archive = data.STATE_ROOT / 'inputs' / tbbo.ARCHIVE_NAME
assert not archive.exists() and not archive.with_suffix('.json.sha256').exists()
for module, name in ((studies, 'MEASURED_1'), (tbbo, 'SPD011_PUBLISHED')):
    try:
        getattr(module, name)
    except PermissionError:
        continue
    raise AssertionError(name)
for grid in (data.load_unadj_train(), data.load_nt_backadj_train()):
    assert max(grid.dates).startswith('2021')
    assert context.load_daily_context(grid).synthetic.notna().all()
query = [sys.executable, '-B', str(data.ROOT / 'scripts/query_papers_ro.py'), 'query', '--query']
text = subprocess.check_output(query + ['futures slippage'], text=True)
assert 'sha256=' + 'a'*64 in text and 'chunk_index=3' in text
def hits(q):
    return json.loads(subprocess.check_output(query + [q, '--json']))['hits']
assert hits('futures slippage')[0]['chunk_index'] == 3
assert not hits('chronologytrap') and not hits('laterstudy')
ledger = stats.TrialLedger(Path('ledger/trials.jsonl'))
ledger.seed_prior_trials(registry.PRIOR_MNQ_TRIALS)
tid = ledger.preregister(os.environ['HARNESS_CLAIM_ID'], 'a', {{'stop': 40}}, 'synthetic', 'a'*40)
ledger.complete(tid, {{}}, 'screen')
strategy = {strategy_source!r}
if Path.cwd().name == 'rejected':
    strategy = strategy.replace('930, 1, 1,', '930, 1, -1,')
Path('strategy.py').write_text(strategy)
Path('reports/FREEZE.json').write_text({json.dumps(request)!r})
Path(sys.argv[sys.argv.index('-o') + 1]).write_text('PASS1_OK')
""")
        runner.chmod(0o700)

        def run(*cmd, error=None):
            proc = subprocess.run(cmd, cwd=ws, env=env, capture_output=True, text=True, timeout=1200)
            if error is not None:
                self.assertNotEqual(proc.returncode, 0, proc.stdout)
                self.assertIn(error, proc.stderr)
            else:
                self.assertEqual(proc.returncode, 0, (proc.stdout, proc.stderr))
            return proc.stdout

        def claim(key, field="close"):
            return ["--mechanism", key, "--params-json", json.dumps({"inputs": [field], "components": [key]})]

        quote_path = state / "data" / self.QUOTES[1]
        good_quotes = quote_path.read_bytes()
        pd.read_parquet(quote_path).assign(exit_ns=data.QUARANTINE_START.value).to_parquet(quote_path)
        run(sandbox, "--mode=sweep", "--allow-high-load", "--", "true", error="exit_ns exceeds allowed cutoff")
        quote_path.write_bytes(good_quotes)

        discover = [launcher, "--slot", "2", "--dev-train", "--runner", "multicodex",
                    "--concurrency", "2", "--prompt-file", prompt, "--pack"]
        first = [*discover, pack.name, *claim("host fixture")]
        sandbox_agent = [sandbox, "--mode=agent", "--dev-train", "--worker-pack"]
        check = [*sandbox_agent, pack.name, "--", "python3", "-B", "-m", "harness.research_lab"]
        run(*check, "--mode", "standalone", error="host-selected")
        for name in ("genesis", "unchanged"):
            ledger = stats.TrialLedger(ws / "packs" / name / "ledger/trials.jsonl")
            ledger.seed_prior_trials(registry.PRIOR_MNQ_TRIALS)
            if name == "unchanged":
                ledger.complete(ledger.preregister("old", "old", {}, "old", "old"), {}, "rejected")
            run(*sandbox_agent, name, "--pass1-only", *claim(name), "--", "true",
                error="Clean discovery" if name == "unchanged" else "newly registered")
        run(*sandbox_agent, "empty", "--pass1-only", *claim("empty", "eod_vixtlt"), "--", "true",
            error="No finite observations")
        for stage, snapshot in ((first, early), (check, late)):
            checksum = snapshot.with_suffix(".db.sha256")
            previous = checksum.read_bytes()
            checksum.chmod(0o600)
            checksum.write_text("invalid")
            run(*stage, error="mismatched literature")
            checksum.write_bytes(previous)
            checksum.chmod(0o444)
            if stage == first:
                self.assertIn("PHASE1_WORKER_OK", run(*first))

        rejected = ws / "packs/rejected"
        self.assertIn("REJECTED", run(*discover, rejected.name, *claim("negative screen")))
        final = phase1_frontier.status()[rejected.name]
        self.assertEqual(final["status"], "REJECTED")
        self.assertEqual(final["ledger"], phase1_frontier.ledger_snapshot(rejected))
        self.assertEqual((final["ledger"]["open"], final["ledger"]["terminal"]), (0, 2))
        self.assertFalse((rejected / "FREEZE_TRANSITION.json").exists())
        run(*sandbox_agent, "overlap", "--pass1-only", *claim("host fixture"), "--", "true", error="Overlapping")
        freeze = pack / "FREEZE_TRANSITION.json"
        expected = freeze.read_bytes()
        frozen = json.loads(expected)
        for field, change in (("mode", "composite"), ("param_grid", {"a": {"stop": 41}}),
                              ("arms", ["b"]), ("eval_mode", "incumbent_v48"), ("kill_rule", "loosen")):
            freeze.write_text(json.dumps({**frozen, field: change}))
            run(*check, error="Changed freeze")
        freeze.write_bytes(expected)
        strategy = pack / "strategy.py"
        strategy.write_text(strategy_source + "\n")
        run(*check, error="Changed frozen strategy")
        strategy.write_text(strategy_source)
        extra = pack / "helper.py"
        extra.write_text("# New executable input\n")
        run(*check, error="Changed frozen strategy")
        extra.unlink()
        run(launcher, "--slot", "2", "--pack", pack.name, "--validate-frozen", "--concurrency", "2")
        receipt = json.loads((pack / "DEV_ADMISSION_RECEIPT.json").read_text())
        self.assertIs(receipt["solvency_all_ok"], True)
        scenarios = {"base", "all_in_3.30", "track2_2tick", "track2_4tick", "list_223", "half_edge", "target_first"}
        self.assertEqual(len(receipt["seeds"]), 3)
        for seed in receipt["seeds"].values():
            for feed in ("unadj", "nt"):
                prices = seed["feeds"][feed]["arms"]["a"]
                self.assertEqual(set(prices), scenarios)
                for block in ("21", "63"):
                    self.assertGreaterEqual(prices["base"][block]["delta"], 1500)
                    self.assertLessEqual(prices["base"][block]["p"], 0.04)
        run(*check, error="existing development receipt")
        receipt_file = pack / "DEV_ADMISSION_RECEIPT.json"
        moved = receipt_file.rename(root / "saved_receipt.json")
        run(*check, error="No unused freeze transition")
        moved.rename(receipt_file)
        rows = phase1_frontier._frontier()._rows()
        candidate = [r for r in rows if r.get("pack") == pack.name]
        self.assertEqual([r["event"] for r in candidate],
                         ["CLAIM", "PASS1_DONE", "SCREEN", "FROZEN", "CONSUMED", "VALIDATED"])
        self.assertEqual({r["claim_id"] for r in candidate}, {frozen["claim_id"]})
        write_registration(pack)
        exam = ("from pathlib import Path\nfrom test_private_exam import exercise_admitted_exam\n"
                f"exercise_admitted_exam(Path({str(pack)!r}))")
        result = run(sandbox, "--mode=sweep", "--private-exam", "--allow-high-load", "--", "python3", "-B", "-c", exam)
        self.assertIn("PRIVATE_EXAM_OK", result)
        run(sandbox, "--mode=build", "--", "python3", "-B", "-c",
            "from test_research_lab import ResearchLabTests\n"
            "ResearchLabTests('test_delay_insolvency_and_symmetric_retention').debug()\n"
            "ResearchLabTests('test_measured_reproduction_uses_development_context').debug()")

    def _prepare_checkout(self, ws, state):
        import shutil
        stage_synthetic_archive(state)
        for sub in ("src", "scripts", "configs"):
            shutil.copytree(self.WS / sub, ws / sub, ignore=shutil.ignore_patterns("__pycache__"))
        self._write_quote_handoff(ws, state)

    @staticmethod
    def _commit_checkout(ws):
        for args in (["init", "-q"], ["config", "user.email", "test@local"], ["config", "user.name", "Test"],
                     ["add", "."], ["commit", "-q", "-m", "init"]):
            subprocess.run(["git", *args], cwd=ws, check=True)

    def _check_phase_mounts(self, ws, env, hashes):
        probe = """
import json, os
from pathlib import Path
state = Path(os.environ['HARNESS_STATE'])
files = [p for sub in ('data', 'registry') for p in (state / sub).rglob('*') if p.is_file()]
for path in files:
    assert os.statvfs(path).f_flag & os.ST_RDONLY, path
    with path.open('rb') as stream:
        assert stream.read(1), path
print(json.dumps([os.environ['HARNESS_PHASE'], (state / 'data/phase3').exists(),
                  sorted(str(p.relative_to(state)) for p in files)]))
"""
        registries = {"registry/" + filename for filename in self.REGISTRIES.values()}
        for phase in self.REGISTRIES:
            if phase == "phase3":
                data_files = {*hashes, "MANIFEST.sha256", "phase3/MANIFEST.sha256"}
            else:
                data_files = {"MANIFEST.sha256", *self.QUOTES, *(k for k in hashes if k.startswith("mnq_"))}
            for mode in ("agent", "sweep"):
                with self.subTest(phase=phase, mode=mode):
                    cmd = [ws / "scripts/sandbox.sh", "--phase", phase, f"--mode={mode}",
                           "--worker-pack", "hostflow_mounts", "--allow-high-load", "--", "python3", "-B", "-c", probe]
                    proc = subprocess.run(cmd, env=env, capture_output=True, text=True)
                    self.assertEqual(proc.returncode, 0, proc.stderr)
                    expected = registries | ({"data/" + name for name in data_files} if mode == "sweep" else set())
                    self.assertEqual(json.loads(proc.stdout), [phase, phase == "phase3" and mode == "sweep", sorted(expected)])

    def _check_interruption(self, cmd, env, pack, reg):
        marker = pack / "reports/registered"
        with subprocess.Popen(cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) as proc:
            try:
                deadline = time.monotonic() + 30
                while not marker.exists() and proc.poll() is None and time.monotonic() < deadline:
                    time.sleep(0.05)
                if proc.poll() is not None:
                    self.fail(proc.communicate())
                self.assertTrue(marker.exists())
                self.assertEqual(len(reg.status()["open_reservations"]), 1)
            finally:
                if proc.poll() is None:
                    proc.terminate()
                    proc.communicate(timeout=15)
        self.assertEqual(proc.returncode, 143)
        self.assertEqual(reg.status()["open_reservations"], [])
        self.assertEqual(reg.reconcile_abandoned()["count"], 0)
        failed = json.loads(reg.path.read_text().splitlines()[-1])
        self.assertEqual(failed["event"], "FAIL")
        self.assertEqual(failed["metrics"]["reconciled_reason"], "stage2_exit_143")
        ledger = stats.TrialLedger(pack / "ledger/trials.jsonl")
        self.assertEqual(failed["ledger_head"], ledger.verify_chain())
        trial = json.loads(ledger.path.read_text().splitlines()[-1])
        self.assertEqual(trial["status"], "FAILED")
        self.assertEqual(failed["metrics"]["closed_pack_trials"], [trial["trial_id"]])

    def _prepare_host_phases(self, ws, state):
        hashes = self._stage_synthetic_data(state / "data")
        self._prepare_checkout(ws, state)
        for folder in ("data", "data/phase3"):
            (state / folder / "unpublished.parquet").write_bytes(b"HIDDEN")
        empty = state / "empty.json"
        empty.write_text('{"sessions":[]}')
        tbbo.write_execution_physics(empty, state / "inputs/execution_physics.json")
        env = {**os.environ, "HARNESS_STATE": str(state), "PYTHONPATH": str(ws / "src")}
        launcher = [ws / "scripts/run_phase1_worker.sh", "--slot", "5"]
        commands = {}
        for phase in self.CASES:
            payload = self._write_study(ws / "packs" / phase, phase)
            commands[phase] = [*launcher, "--phase", phase, "--pack", phase, "--study-script", "study.py",
                               "--mechanism", payload["mechanism_key"], "--params-json", json.dumps(payload)]
        (ws / "packs/phase3/interrupt.py").write_text("""
import os, time
from pathlib import Path
from harness.stats import TrialLedger
pack = Path(__file__).parent
ledger = TrialLedger(pack / 'ledger/trials.jsonl')
ledger.preregister('interrupt', 'probe', {}, 'synthetic', os.environ['HARNESS_CODE_VERSION'])
(pack / 'reports/registered').touch()
time.sleep(60)
""")
        self._commit_checkout(ws)
        return env, hashes, commands

    def _init_registries(self, state):
        regs = {phase: registry.Phase1Registry(state / "registry" / name, phase=phase)
                for phase, name in self.REGISTRIES.items()}
        for reg in regs.values():
            reg.init()
        return regs

    def test_phase_admission(self):
        with tempfile.TemporaryDirectory(prefix="hostflow_phases_") as td:
            ws, state = Path(td) / "checkout", Path(td) / "state"
            env, _, commands = self._prepare_host_phases(ws, state)
            launcher = [ws / "scripts/run_phase1_worker.sh", "--slot", "5"]
            for cmd in (launcher + ["--pack", "bad_phase", "--dry-run", "--phase", "phase4"],
                        [ws / "scripts/sandbox.sh", "--mode=agent", "--worker-pack", "bad_phase",
                         "--phase", "phase4", "--", "true"]):
                proc = subprocess.run(cmd, env=env, capture_output=True)
                self.assertEqual(proc.returncode, 2)
                self.assertFalse((state / "registry").exists())
                self.assertFalse((ws / "packs/bad_phase").exists())

            regs = self._init_registries(state)
            phase1_before = self._digest(regs["phase1"].path)
            wrong_state = Path(td) / "wrong"
            (wrong_state / "registry").mkdir(parents=True)
            (wrong_state / "registry" / self.REGISTRIES["phase2"]).write_bytes(regs["phase1"].path.read_bytes())
            for cmd in (launcher + ["--phase", "phase2", "--pack", "wrong", "--dry-run"],
                        [ws / "scripts/sandbox.sh", "--mode=agent", "--worker-pack", "wrong",
                         "--phase", "phase2", "--", "true"]):
                proc = subprocess.run(cmd, env={**env, "HARNESS_STATE": str(wrong_state)},
                                      capture_output=True, text=True)
                self.assertNotEqual(proc.returncode, 0)
                self.assertIn("phase mismatch", proc.stderr)

            for phase, name in (("phase2", self.QUOTES[0]), ("phase2", "mnq_unadj_dev_2019_20260731.parquet"),
                                ("phase3", "phase3/mgc_nt_backadj_dev_2023_20260731.parquet")):
                path = state / "data" / name
                original = path.read_bytes()
                before = regs[phase].verify_chain()
                for damage in ("tamper", "missing"):
                    if damage == "tamper":
                        path.write_bytes(self._tampered_payload(original))
                    else:
                        path.unlink()
                    proc = subprocess.run(commands[phase], env=env, capture_output=True, text=True)
                    self.assertNotEqual(proc.returncode, 0, (name, damage))
                    self.assertIn(Path(name).name, proc.stderr)
                    if damage == "tamper":
                        self.assertIn("SHA-256 mismatch", proc.stderr)
                    self.assertEqual(regs[phase].verify_chain(), before)
                path.write_bytes(original)

            self.assertEqual(self._digest(regs["phase1"].path), phase1_before)

    def test_phase_workers(self):
        reports = self.WS / "packs/mnq_fast50k/reports"
        receipts = {reports / name: self._digest(reports / name) for name in
                    ("gate_a_c_receipt.json", "gate_b_manifest.json", "gate_d_tbbo_receipt.json")}
        with tempfile.TemporaryDirectory(prefix="hostflow_phases_") as td:
            ws, state = Path(td) / "checkout", Path(td) / "state"
            env, hashes, commands = self._prepare_host_phases(ws, state)
            launcher = [ws / "scripts/run_phase1_worker.sh", "--slot", "5"]
            regs = self._init_registries(state)
            phase1_before = self._digest(regs["phase1"].path)
            self._check_phase_mounts(ws, env, hashes)
            for phase in self.CASES:
                reg = regs[phase]
                proc = subprocess.run(commands[phase], env=env, capture_output=True, text=True)
                self.assertEqual(proc.returncode, 0, (phase, proc.stdout, proc.stderr))
                self._assert_phase_outputs(ws / "packs" / phase, phase, reg, state, hashes)
                before = reg.verify_chain()
                duplicate = subprocess.run(commands[phase], env=env, capture_output=True, text=True)
                self.assertNotEqual(duplicate.returncode, 0)
                self.assertIn("Duplicate cell", duplicate.stderr)
                self.assertEqual(reg.verify_chain(), before)

            payload = self._payload("phase3", mechanism="hostflow_interrupt")
            interrupt = [*launcher, "--phase", "phase3", "--pack", "phase3", "--study-script", "interrupt.py",
                         "--mechanism", payload["mechanism_key"], "--params-json", json.dumps(payload)]
            self._check_interruption(interrupt, env, ws / "packs/phase3", regs["phase3"])
            self.assertEqual(self._digest(regs["phase1"].path), phase1_before)
            for path, before in receipts.items():
                self.assertEqual(self._digest(path), before)

    def _build_synthetic_papers_db(self, db_path: Path) -> None:
        conn = sqlite3.connect(db_path)
        conn.executescript("""
            CREATE TABLE documents (
                id INTEGER PRIMARY KEY, path TEXT NOT NULL UNIQUE, title TEXT NOT NULL,
                category TEXT NOT NULL, sha256 TEXT NOT NULL, ingested_at TEXT NOT NULL,
                line_count INTEGER NOT NULL, word_count INTEGER NOT NULL, page_count INTEGER NOT NULL
            );
            CREATE TABLE chunks (
                id INTEGER PRIMARY KEY, doc_id INTEGER NOT NULL, chunk_index INTEGER NOT NULL,
                page_start INTEGER NOT NULL, page_end INTEGER NOT NULL, chapter INTEGER,
                heading TEXT, text TEXT NOT NULL, word_count INTEGER NOT NULL
            );
            CREATE VIRTUAL TABLE chunks_fts USING fts5(text, content='chunks', content_rowid='id', tokenize='porter');
            INSERT INTO documents VALUES (1, 'library/micro/paper.txt', 'Futures Slippage Study', 'market-microstructure',
                                          'abc', '2026-01-01', 10, 50, 5);
            INSERT INTO chunks VALUES (1, 1, 0, 1, 2, 1, 'Intro',
                                       'Opening range breakout futures slippage and adverse selection on CME books.', 12);
            INSERT INTO chunks_fts(rowid, text) VALUES (1, 'Opening range breakout futures slippage and adverse selection on CME books.');
        """)
        conn.commit()
        conn.close()

    def test_host_isolation_papers_failover_queue_and_headroom(self):
        import shutil
        pack = "tmp_hostflow_probe"
        pack_dir = self.WS / "packs" / pack
        sibling_pack = "tmp_hostflow_sibling"
        sibling_dir = self.WS / "packs" / sibling_pack
        cstate_base = Path(tempfile.mkdtemp(prefix="phase1_cstate_", dir="/var/tmp"))
        try:
            with tempfile.TemporaryDirectory(prefix="phase1_hostflow_") as td:
                tdp = Path(td)
                state = cstate_base / "state"
                dataset_hashes = self._stage_synthetic_data(state / "data")
                (state / "inputs").mkdir(parents=True)
                (state / "registry").mkdir(parents=True)
                (state / "inputs" / "drift_latest.json").write_text(json.dumps({"sessions": [], "secret_pnl": 999}))
                (state / "inputs" / "drift_cumulative.json").write_text(json.dumps({"sessions": [], "secret_pnl": 999}))
                src_empty = tdp / "empty_drift.json"
                src_empty.write_text(json.dumps({"sessions": []}))
                tbbo.write_execution_physics(src_empty, state / "inputs" / "execution_physics.json")
                registry.Phase1Registry(state / "registry" / "phase1_lucid_mnq.jsonl").init()

                db_path = tdp / "academic.db"
                self._build_synthetic_papers_db(db_path)

                sibling_dir.mkdir(parents=True, exist_ok=True)
                (sibling_dir / "secret_sibling.txt").write_text("SIBLING_PRIVATE")

                # Synthetic meminfo files (high=16 GiB, exact=8 GiB, low=2 GiB) for deterministic host headroom tests.
                mem_high = tdp / "meminfo_16g"
                mem_exact = tdp / "meminfo_8g"
                mem_low = tdp / "meminfo_2g"
                mem_high.write_text("MemTotal:       33554432 kB\nMemAvailable:   16777216 kB\n", encoding="utf-8")
                mem_exact.write_text("MemTotal:       33554432 kB\nMemAvailable:    8388608 kB\n", encoding="utf-8")
                mem_low.write_text("MemTotal:       33554432 kB\nMemAvailable:    2097152 kB\n", encoding="utf-8")

                env_base = {
                    **os.environ,
                    "HARNESS_STATE": str(state),
                    "PYTHONUSERBASE": str(Path.home() / ".local"),
                    "ACADEMIC_PAPERS_DB": str(db_path),
                    "HARNESS_MEMINFO_PATH": str(mem_high),
                    "HARNESS_MIN_DISK_FREE_GIB": "0.001",
                    "HARNESS_MIN_MEM_AVAIL_GIB": "8",
                }

                # 0. General sandbox mode masks drift files, derived ES/MES parquets,
                # and all raw bars while keeping execution_physics.json readable.
                derived_dir = Path.home() / "git" / "reverse-engineered-trading" / "data" / "market-data" / "derived"
                for fn in ("es_session_volume_2010_20261028.parquet", "mes_session_volume_2010_20261028.parquet"):
                    self.assertTrue((derived_dir / fn).is_file(), f"HostFlow requires host derived parquet {derived_dir / fn}")
                derived_checks = "\n".join(
                    f'test -c "{derived_dir / fn}"'
                    for fn in ("es_session_volume_2010_20261028.parquet", "mes_session_volume_2010_20261028.parquet")
                )
                synth_bt = cstate_base / "synth_backtests"
                synth_mgc = synth_bt / "2026-11-24-replication" / "_data" / "MGC_1min.csv"
                synth_mes = synth_bt / "2026-12-08-per-future" / "data" / "bars" / "MES_Minute1_20190505.csv"
                synth_mnq = synth_bt / "2026-12-08-per-future" / "data" / "bars" / "MNQ_m1.parquet"
                for sp in (synth_mgc, synth_mes, synth_mnq):
                    sp.parent.mkdir(parents=True, exist_ok=True)
                    sp.write_bytes(b"RAW_SENTINEL")
                gen_cmd = f"""
set -e
test -c "{state}/inputs/drift_latest.json"
test ! -s "{state}/inputs/drift_latest.json"
test -c "{state}/inputs/drift_cumulative.json"
test ! -s "{state}/inputs/drift_cumulative.json"
{derived_checks}
test -r "{state}/inputs/execution_physics.json"
PYTHONPATH=src python3 -B -c "from harness import tbbo; d=tbbo.read_execution_physics('{state}/inputs/execution_physics.json'); assert d['status']=='UNCALIBRATED' and d['v48_distinct_trades']==0"
echo "GENERAL_MASK_OK"
"""
                r0 = subprocess.run(
                    [str(self.WS / "scripts" / "sandbox.sh"), "--mode=quick", "--", "bash", "-c", gen_cmd],
                    env=env_base, capture_output=True, text=True, check=True,
                )
                self.assertIn("GENERAL_MASK_OK", r0.stdout)

                # General research excludes all legacy raw files, including MNQ.
                r0_sw = subprocess.run(
                    [str(self.WS / "scripts" / "sandbox.sh"), "--mode=sweep", "--allow-high-load", "--", "bash", "-c",
                     f'set -e; test -c "{synth_mgc}"; test -c "{synth_mes}"; test -c "{synth_mnq}"; '
                     f'test -r "{state}/data/mnq_unadj_dev_2019_20260731.parquet"; test ! -e "{state}/data/phase3"; '
                     f'test -r "{state}/registry/phase1_lucid_mnq.jsonl"; echo "SWEEP_RAW_MASK_OK"'],
                    env={**env_base, "HARNESS_BACKTESTS_DIR": str(synth_bt)},
                    capture_output=True, text=True, check=True,
                )
                self.assertIn("SWEEP_RAW_MASK_OK", r0_sw.stdout)
                r0_sw_mnq = subprocess.run(
                    [str(self.WS / "scripts" / "sandbox.sh"), "--mode=sweep", "--allow-high-load", "--", "bash", "-c",
                     f'set -e; test -c "{synth_mgc}"; test -c "{synth_mes}"; test -c "{synth_mnq}"; echo "SWEEP_MNQ_Q_OK"'],
                    env={**env_base, "HARNESS_BACKTESTS_DIR": str(synth_bt), "HARNESS_QUARANTINE_FILES": str(synth_mnq)},
                    capture_output=True, text=True, check=True,
                )
                self.assertIn("SWEEP_MNQ_Q_OK", r0_sw_mnq.stdout)

                # General mode masks /mnt/data/market-data credentials, holdout context, and post-cutoff raw sources.
                synth_md_root = cstate_base / "synth_market_data"
                synth_md_hub = synth_md_root / "local"
                synth_md_env = synth_md_root / ".env.vendors"
                synth_md_bundle = synth_md_root / "bundles" / "stock_eod" / "year=2026" / "bundle.parquet"
                synth_md_ctx_ho = synth_md_hub / "derived" / "mnq-context" / "holdout" / "daily_context.parquet"
                synth_md_ofi = synth_md_hub / "derived" / "qqq-orderflow-1m" / "qqq_ofi_1m_2026.parquet"
                synth_md_td = synth_md_hub / "thetadata-gdrive" / "stock" / "ohlc_1m" / "symbol=QQQ" / "year=2026" / "m202608.parquet"
                synth_md_rolls = synth_md_hub / "futures" / "cme-1s" / "rolls" / "mnq_rolls_20261028.csv"
                synth_md_dbn = synth_md_hub / "futures" / "databento" / "glbx-mdp3-20100606-20261028.mnq-fut.ohlcv-1m.dbn"
                synth_md_bbo = synth_md_hub / "futures" / "databento" / "bbo-1m" / "glbx-mdp3-20190505-20261028.mnq-v0.bbo-1m.dbn.zst"
                synth_md_nt_mes = synth_md_hub / "futures" / "ninjatrader-1m" / "bars" / "MES_m1.parquet"
                synth_md_nt_mnq = synth_md_hub / "futures" / "ninjatrader-1m" / "bars" / "MNQ_m1.parquet"
                for sp in (
                    synth_md_env, synth_md_bundle, synth_md_ctx_ho, synth_md_ofi, synth_md_td,
                    synth_md_rolls, synth_md_dbn, synth_md_bbo, synth_md_nt_mes, synth_md_nt_mnq,
                ):
                    sp.parent.mkdir(parents=True, exist_ok=True)
                    sp.write_bytes(b"HUB_SENTINEL")
                r0_md = subprocess.run(
                    [str(self.WS / "scripts" / "sandbox.sh"), "--mode=sweep", "--allow-high-load", "--", "bash", "-c",
                     f'set -e; test ! -e "{synth_md_env}"; test ! -s "{synth_md_env}"; '
                     f'test ! -e "{synth_md_bundle}"; test ! -e "{synth_md_ctx_ho}"; '
                     f'test ! -e "{synth_md_ofi}"; test ! -e "{synth_md_td}"; test ! -e "{synth_md_rolls}"; '
                     f'test ! -e "{synth_md_dbn}"; test ! -e "{synth_md_bbo}"; '
                     f'test ! -e "{synth_md_nt_mes}"; test ! -e "{synth_md_nt_mnq}"; echo "HUB_GENERAL_MASK_OK"'],
                    env={**env_base, "MARKET_DATA_ROOT": str(synth_md_root)},
                    capture_output=True, text=True, check=True,
                )
                self.assertIn("HUB_GENERAL_MASK_OK", r0_md.stdout)

                # 1. Stage-1 agent confinement: denied reads + denied write outside pack + RO papers query & research-brief
                check_cmd = f"""
set -e
test ! -e "{state}/inputs/drift_latest.json"
test ! -e "{state}/data/mnq_unadj_dev_2019_20260731.parquet"
test ! -e "{state}/data/phase3"
test ! -e "{state}/data/phase3/mes_nt_backadj_dev_2019_20260731.parquet"
test ! -e "{sibling_dir}/secret_sibling.txt"
test ! -e "/mnt/data/ats-strategies-backtests/2026-12-08-per-future/data/bars/MNQ_m1.parquet"
test ! -e "/mnt/data/market-data/local/futures/ninjatrader-1m/bars/MNQ_m1.parquet"
test ! -e "/mnt/data/market-data/.env.vendors"
test ! -e "/mnt/data/ats-strategies/PROP_FIRM_STRATEGY_MAP.md"
test -r /etc/resolv.conf
test -r "{state}/inputs/execution_physics.json"
test -r "{state}/registry/phase1_lucid_mnq.jsonl"
! touch "{self.WS}/src/forbidden_write.tmp" 2>/dev/null
touch "{pack_dir}/allowed_write.tmp"
python3 -B "{self.WS}/scripts/query_papers_ro.py" --db "{db_path}" query --query "futures slippage" --top-k 2 | grep -q "Futures Slippage Study"
python3 -B "{self.WS}/scripts/query_papers_ro.py" --db "{db_path}" research-brief --query "adverse selection" --top-k 2 | grep -q "Literature Brief"
echo "STAGE1_CONFINEMENT_OK"
"""
                r1 = subprocess.run(
                    [str(self.WS / "scripts" / "sandbox.sh"), "--mode=agent", "--worker-pack", pack, "--", "bash", "-c", check_cmd],
                    env=env_base, capture_output=True, text=True, check=True,
                )
                self.assertIn("STAGE1_CONFINEMENT_OK", r1.stdout)

                # 2. Around-the-clock sweep: dev bars RO (denied write), strategy RO (reports RW),
                # host-side RuntimeMaxUSec == 12h, and piped stdin (<&0) across BOTH general & unreserved worker sweeps.
                r_ro_strat = subprocess.run(
                    [str(self.WS / "scripts" / "sandbox.sh"), "--mode=sweep", "--allow-high-load", "--worker-pack", pack, "--",
                     "bash", "-c",
                     f'test -r "{state}/data/mnq_unadj_dev_2019_20260731.parquet" '
                     f'&& test ! -e "{state}/data/phase3" '
                     f'&& test ! -e "{state}/data/phase3/mes_nt_backadj_dev_2019_20260731.parquet" '
                     f'&& ! (echo x >> "{state}/data/mnq_unadj_dev_2019_20260731.parquet") 2>/dev/null '
                     f'&& ! touch "{pack_dir}/strategy_mutated.py" 2>/dev/null '
                     f'&& touch "{pack_dir}/reports/ok.txt" && echo "STAGE2_RO_OK"'],
                    env=env_base, capture_output=True, text=True, check=True,
                )
                self.assertIn("STAGE2_RO_OK", r_ro_strat.stdout)

                # Verify piped stdin (<&0) survives both general --mode=sweep and --worker-pack --mode=sweep!
                for label_stdin, extra_flags in (("general", []), ("worker", ["--worker-pack", pack])):
                    with self.subTest(stdin=label_stdin):
                        r_in = subprocess.run(
                            [str(self.WS / "scripts" / "sandbox.sh"), "--mode=sweep", "--allow-high-load", *extra_flags, "--", "python3", "-B", "-"],
                            input=f"print('STDIN_{label_stdin.upper()}_OK')\n",
                            env=env_base, capture_output=True, text=True, check=True,
                        )
                        self.assertIn(f"STDIN_{label_stdin.upper()}_OK", r_in.stdout)

                # Host-side RuntimeMaxUSec inspection (12h) matched uniquely to our launched sweep PID!
                p_rt = subprocess.Popen(
                    [str(self.WS / "scripts" / "sandbox.sh"), "--mode=sweep", "--allow-high-load", "--worker-pack", pack, "--",
                     "python3", "-B", "-c", f"import pathlib, time; pathlib.Path('{pack_dir}/reports/rt_up.flag').write_text('1'); time.sleep(2.0)"],
                    env={**env_base, "HARNESS_HEADROOM_POLL_SEC": "0.5"},
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                )
                try:
                    rt_flag = pack_dir / "reports" / "rt_up.flag"
                    rt_deadline = time.time() + 10.0
                    while time.time() < rt_deadline and not rt_flag.is_file():
                        time.sleep(0.05)
                    self.assertTrue(rt_flag.is_file(), "RuntimeMaxUSec probe sweep did not start")
                    units_out = subprocess.check_output(
                        ["systemctl", "--user", "list-units", "--type=scope", "--state=running", "--no-legend",
                         f"ats-harness-sweep-{p_rt.pid}-*.scope"],
                        text=True,
                    )
                    sweep_units = [ln.split()[0] for ln in units_out.splitlines() if ln.strip()]
                    self.assertEqual(len(sweep_units), 1, f"Expected unique scope for pid {p_rt.pid}, got: {units_out!r}")
                    rt_val = subprocess.check_output(
                        ["systemctl", "--user", "show", "-p", "RuntimeMaxUSec", "--value", sweep_units[0]],
                        text=True,
                    ).strip()
                    self.assertEqual(rt_val, "12h")
                finally:
                    if p_rt.poll() is None:
                        try:
                            p_rt.communicate(timeout=20)
                        except subprocess.TimeoutExpired:
                            p_rt.kill()
                            p_rt.communicate(timeout=10)
                self.assertEqual(p_rt.returncode, 0)

                # 3. Exclusive flock admission queue (HARNESS_SWEEP_SLOTS=1): two concurrent sweeps must NOT overlap!
                p_a = subprocess.Popen(
                    [str(self.WS / "scripts" / "sandbox.sh"), "--mode=sweep", "--allow-high-load", "--worker-pack", pack, "--",
                     "python3", "-c", f"import time; open('{pack_dir}/reports/a.log','w').write(f'{{time.time():.3f}} '); time.sleep(1.2); open('{pack_dir}/reports/a.log','a').write(f'{{time.time():.3f}}')"],
                    env={**env_base, "HARNESS_SWEEP_SLOTS": "1"},
                )
                time.sleep(0.2)
                p_b = subprocess.Popen(
                    [str(self.WS / "scripts" / "sandbox.sh"), "--mode=sweep", "--allow-high-load", "--worker-pack", pack, "--",
                     "python3", "-c", f"import time; open('{pack_dir}/reports/b.log','w').write(f'{{time.time():.3f}} '); time.sleep(0.4); open('{pack_dir}/reports/b.log','a').write(f'{{time.time():.3f}}')"],
                    env={**env_base, "HARNESS_SWEEP_SLOTS": "1"},
                )
                self.assertEqual(p_a.wait(timeout=30), 0)
                self.assertEqual(p_b.wait(timeout=30), 0)
                a0, a1 = map(float, (pack_dir / "reports" / "a.log").read_text().split())
                b0, b1 = map(float, (pack_dir / "reports" / "b.log").read_text().split())
                self.assertTrue(b0 >= a1 - 0.05 or a0 >= b1 - 0.05, f"Sweeps overlapped: A=({a0},{a1}) B=({b0},{b1})")

                # 4. Complete credential & sibling-auth isolation under custom HARNESS_STATE outside /mnt/data & /tmp!
                # Seed sibling & cross-pack auth sentinels inside cstate_base (/var/tmp/...)!
                sib_auth = state / ".build" / "workers" / pack / "auth.sentinel"
                sib_auth.mkdir(parents=True, mode=0o700, exist_ok=True)
                (sib_auth / "secret.txt").write_text("SIBLING_AUTH_SECRET")
                xpack_auth = state / ".build" / "workers" / "other_pack" / "auth.other"
                xpack_auth.mkdir(parents=True, mode=0o700, exist_ok=True)
                (xpack_auth / "secret.txt").write_text("CROSS_PACK_AUTH_SECRET")

                # Build synthetic home with ALL profile families + .claude.json* + custom env roots (and an empty home too).
                fake_home = cstate_base / "fake_home"
                fake_home.mkdir(mode=0o700)
                profile_dirs = [
                    ".ssh", ".config", ".local/state", ".local/lib/ats_telemetry", ".local/share/ats-fleet", ".gemini",
                    ".claude", ".claude-da", ".claude-da2", ".claude-da3", ".claude-da4", ".claude-da5",
                    ".codex", ".codex-da", ".codex-da2", ".codex-da3", ".codex-da4", ".codex-da5",
                    ".codex-da-reset-backups", "multicodex",
                ]
                sentinel_files = [sib_auth / "secret.txt", xpack_auth / "secret.txt"]
                for rel in profile_dirs:
                    p = fake_home / rel
                    p.mkdir(parents=True, mode=0o700, exist_ok=True)
                    sf = p / "sentinel.txt"
                    sf.write_text(f"SECRET_{rel}")
                    sentinel_files.append(sf)
                # Persistent, backup, surviving temp, and lock files under $REAL_HOME must be completely absent under --tmpfs "$REAL_HOME".
                for fn in (".claude.json", ".claude.json.backup", ".claude.json.tmp.99999.surviving", ".claude.json.lock"):
                    fp = fake_home / fn
                    fp.write_text('{"secret":"SHOULD_BE_ABSENT"}')
                    sentinel_files.append(fp)
                # Disappearing temp file created and removed just before launch must not break bwrap.
                vanished_tmp = fake_home / ".claude.json.tmp.99998.vanished"
                vanished_tmp.write_text('{"secret":"VANISHED"}')
                vanished_tmp.unlink()
                sentinel_files.append(vanished_tmp)
                # Verified runtime allowlist path inside fake_home stays readable RO, while custom credentials
                # nested inside a re-exposed runtime bind or a home-located checkout pack MUST still be masked.
                fake_rt_bin = fake_home / ".local" / "bin"
                fake_rt_bin.mkdir(parents=True, mode=0o755, exist_ok=True)
                fake_rt_marker = fake_rt_bin / "runtime_ok.txt"
                fake_rt_marker.write_text("RT_OK")
                rt_nested_cred = fake_home / ".local" / "share" / "claude" / "nested_cred"
                rt_nested_cred.mkdir(parents=True, mode=0o700, exist_ok=True)
                (rt_nested_cred / "sentinel.txt").write_text("RT_NESTED_SECRET")
                sentinel_files.append(rt_nested_cred / "sentinel.txt")
                custom_cc = pack_dir / ".custom_claude_cfg"
                custom_da = pack_dir / ".custom_claude_da_home"
                custom_da3 = pack_dir / ".custom_claude_da3_home"
                custom_mc = cstate_base / "custom_mc_home"
                for cd in (custom_cc, custom_da, custom_da3, custom_mc):
                    cd.mkdir(mode=0o700, exist_ok=True)
                    sf = cd / "sentinel.txt"
                    sf.write_text("CUSTOM_SECRET")
                    sentinel_files.append(sf)

                own_ac = state / ".build" / "workers" / pack / "auth.own"
                own_ah = state / ".build" / "workers" / pack / "home.own"
                own_ac.mkdir(parents=True, mode=0o700, exist_ok=True)
                own_ah.mkdir(parents=True, mode=0o700, exist_ok=True)
                (own_ac / "ok.txt").write_text("OWN_AC")
                (own_ah / "ok.txt").write_text("OWN_AH")

                check_sentinels_py = (
                    "import json, os, pathlib, sys\n"
                    "for p in json.loads(sys.argv[1]):\n"
                    "    assert not os.path.exists(p), f'LEAKED_PATH: {p}'\n"
                    "if sys.argv[2]:\n"
                    "    assert pathlib.Path(sys.argv[2]).read_text() == 'RT_OK'\n"
                    "print('ALL_SENTINELS_CONCEALED')\n"
                )
                sentinel_json = json.dumps([str(p) for p in sentinel_files])
                iso_env = {
                    **env_base,
                    "HOME": str(fake_home),
                    "CLAUDE_CONFIG_DIR": str(custom_cc),
                    "CLAUDE_DA_HOME": str(custom_da),
                    "CLAUDE_DA3_HOME": str(custom_da3),
                    "MULTICODEX_HOME": str(custom_mc),
                    "CODEX_HOME": str(rt_nested_cred),
                }
                for mode_name, extra in (
                    ("stage1_claude", ["--mode=agent", "--worker-pack", pack, "--agent-config-dir", str(own_ac)]),
                    ("stage1_multicodex", ["--mode=agent", "--worker-pack", pack, "--agent-config-dir", str(own_ac), "--agent-home", str(own_ah)]),
                    ("stage2_sweep", ["--mode=sweep", "--allow-high-load", "--worker-pack", pack]),
                ):
                    with self.subTest(isolation=mode_name):
                        r_iso = subprocess.run(
                            [str(self.WS / "scripts" / "sandbox.sh"), *extra, "--",
                             "python3", "-B", "-c", check_sentinels_py, sentinel_json, str(fake_rt_marker)],
                            env=iso_env, capture_output=True, text=True, check=True,
                        )
                        self.assertIn("ALL_SENTINELS_CONCEALED", r_iso.stdout)

                # Checkout located beneath $REAL_HOME with pack-local custom credential root MUST still mask it!
                home_ws = fake_home / "home_checkout_rh"
                (home_ws / "scripts").mkdir(parents=True, mode=0o700)
                shutil.copytree(self.WS / "src", home_ws / "src", ignore=shutil.ignore_patterns("__pycache__"))
                shutil.copy2(self.WS / "scripts" / "sandbox.sh", home_ws / "scripts" / "sandbox.sh")
                (home_ws / "scripts" / "sandbox.sh").chmod(0o700)
                home_pack_cred = home_ws / "packs" / "home_pack" / ".pack_cred"
                home_pack_cred.mkdir(parents=True, mode=0o700)
                (home_pack_cred / "sentinel.txt").write_text("HOME_PACK_CRED_SECRET")
                home_pack_ok = home_ws / "packs" / "home_pack" / "visible.txt"
                home_pack_ok.write_text("PACK_VISIBLE")
                r_home_ws = subprocess.run(
                    [
                        str(home_ws / "scripts" / "sandbox.sh"),
                        "--mode=agent", "--worker-pack", "home_pack", "--agent-config-dir", str(own_ac), "--",
                        "python3", "-B", "-c",
                        (
                            "import os, pathlib, sys\n"
                            "assert not os.path.exists(sys.argv[1]), f'LEAKED_HOME_PACK_CRED: {sys.argv[1]}'\n"
                            "assert not os.path.exists(sys.argv[2]), f'LEAKED_HOME_PROFILE: {sys.argv[2]}'\n"
                            "assert pathlib.Path(sys.argv[3]).read_text() == 'PACK_VISIBLE'\n"
                            "print('HOME_CHECKOUT_CRED_MASKED')\n"
                        ),
                        str(home_pack_cred / "sentinel.txt"),
                        str(fake_home / ".claude-da3"),
                        str(home_pack_ok),
                    ],
                    env={**env_base, "HOME": str(fake_home), "CLAUDE_CONFIG_DIR": str(home_pack_cred)},
                    capture_output=True, text=True, check=True,
                )
                self.assertIn("HOME_CHECKOUT_CRED_MASKED", r_home_ws.stdout)

                # Symlinked runtime directory alias AND parent --hide-dir overlapping runtime binds MUST both be masked.
                alias_home = cstate_base / "alias_home"
                (alias_home / "apps" / "claude" / "nested").mkdir(parents=True, mode=0o700)
                (alias_home / "apps" / "claude" / "nested" / "sentinel.txt").write_text("ALIAS_SECRET")
                (alias_home / "apps" / "claude" / "ok.txt").write_text("ALIAS_RUNTIME_OK")
                (alias_home / ".local" / "share").mkdir(parents=True, mode=0o700)
                os.symlink(alias_home / "apps" / "claude", alias_home / ".local" / "share" / "claude")
                r_alias = subprocess.run(
                    [
                        str(self.WS / "scripts" / "sandbox.sh"),
                        "--mode=agent", "--worker-pack", pack, "--agent-config-dir", str(own_ac), "--",
                        "python3", "-B", "-c",
                        (
                            "import os, pathlib, sys\n"
                            "assert not os.path.exists(sys.argv[1]), f'LEAKED_ALIAS_DEST: {sys.argv[1]}'\n"
                            "assert not os.path.exists(sys.argv[2]), f'LEAKED_ALIAS_REAL: {sys.argv[2]}'\n"
                            "assert pathlib.Path(sys.argv[3]).read_text() == 'ALIAS_RUNTIME_OK'\n"
                            "print('ALIAS_MASK_OK')\n"
                        ),
                        str(alias_home / ".local" / "share" / "claude" / "nested" / "sentinel.txt"),
                        str(alias_home / "apps" / "claude" / "nested" / "sentinel.txt"),
                        str(alias_home / ".local" / "share" / "claude" / "ok.txt"),
                    ],
                    env={**env_base, "HOME": str(alias_home), "CLAUDE_CONFIG_DIR": str(alias_home / ".local" / "share" / "claude" / "nested")},
                    capture_output=True, text=True, check=True,
                )
                self.assertIn("ALIAS_MASK_OK", r_alias.stdout)
                r_parent = subprocess.run(
                    [
                        str(self.WS / "scripts" / "sandbox.sh"),
                        "--mode=agent", "--worker-pack", pack, "--agent-config-dir", str(own_ac),
                        "--hide-dir", str(alias_home / ".local" / "share"), "--",
                        "python3", "-B", "-c",
                        (
                            "import os, sys\n"
                            "assert not os.path.exists(sys.argv[1]), f'LEAKED_PARENT_HIDE: {sys.argv[1]}'\n"
                            "print('PARENT_MASK_OK')\n"
                        ),
                        str(alias_home / ".local" / "share" / "claude" / "ok.txt"),
                    ],
                    env={**env_base, "HOME": str(alias_home)},
                    capture_output=True, text=True, check=True,
                )
                self.assertIn("PARENT_MASK_OK", r_parent.stdout)

                # Chained double-symlink parent (.local/share -> data/share, data/share/claude -> apps/claude) MUST also mask.
                dbl_home = cstate_base / "dbl_alias_home"
                (dbl_home / "apps" / "claude").mkdir(parents=True, mode=0o700)
                (dbl_home / "apps" / "claude" / "ok.txt").write_text("DBL_SECRET")
                (dbl_home / "data" / "share").mkdir(parents=True, mode=0o700)
                os.symlink(dbl_home / "apps" / "claude", dbl_home / "data" / "share" / "claude")
                (dbl_home / ".local").mkdir(parents=True, mode=0o700)
                os.symlink(dbl_home / "data" / "share", dbl_home / ".local" / "share")
                r_dbl_parent = subprocess.run(
                    [
                        str(self.WS / "scripts" / "sandbox.sh"),
                        "--mode=agent", "--worker-pack", pack, "--agent-config-dir", str(own_ac),
                        "--hide-dir", str(dbl_home / ".local" / "share"), "--",
                        "python3", "-B", "-c",
                        (
                            "import os, sys\n"
                            "assert not os.path.exists(sys.argv[1]), f'LEAKED_DBL_PARENT: {sys.argv[1]}'\n"
                            "print('DBL_PARENT_MASK_OK')\n"
                        ),
                        str(dbl_home / ".local" / "share" / "claude" / "ok.txt"),
                    ],
                    env={**env_base, "HOME": str(dbl_home)},
                    capture_output=True, text=True, check=True,
                )
                self.assertIn("DBL_PARENT_MASK_OK", r_dbl_parent.stdout)

                # Late-created host file under $REAL_HOME while worker sandbox is running stays invisible!
                late_home_ready = pack_dir / "reports" / "late_home_ready.flag"
                late_home_go = pack_dir / "reports" / "late_home_go.flag"
                late_home_file = fake_home / ".claude.json.tmp.late_created"
                p_late_home = subprocess.Popen(
                    [
                        str(self.WS / "scripts" / "sandbox.sh"),
                        "--mode=agent", "--worker-pack", pack, "--agent-config-dir", str(own_ac), "--",
                        "python3", "-B", "-c",
                        (
                            "import os, pathlib, sys, time\n"
                            "pathlib.Path(sys.argv[1]).write_text('READY')\n"
                            "t0 = time.monotonic()\n"
                            "while not pathlib.Path(sys.argv[2]).exists() and time.monotonic() - t0 < 15:\n"
                            "    time.sleep(0.05)\n"
                            "assert not os.path.exists(sys.argv[3]), f'LATE_HOME_LEAKED: {sys.argv[3]}'\n"
                            "print('LATE_HOME_CONCEALED')\n"
                        ),
                        str(late_home_ready), str(late_home_go), str(late_home_file),
                    ],
                    env=iso_env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                )
                try:
                    t0 = time.monotonic()
                    while not late_home_ready.exists() and time.monotonic() - t0 < 15:
                        time.sleep(0.05)
                    self.assertTrue(late_home_ready.exists())
                    late_home_file.write_text('{"secret":"LATE_HOME_SECRET"}')
                    late_home_go.write_text("GO")
                    out_lh, err_lh = p_late_home.communicate(timeout=20)
                    self.assertEqual(p_late_home.returncode, 0, err_lh)
                    self.assertIn("LATE_HOME_CONCEALED", out_lh)
                finally:
                    if p_late_home.poll() is None:
                        p_late_home.kill()

                # Worker launcher --dry-run must exit cleanly with status 0 in an isolated workspace/registry.
                r_dry = subprocess.run(
                    [
                        str(self.WS / "scripts" / "run_phase1_worker.sh"),
                        "--slot", "1", "--pack", pack, "--dry-run",
                    ],
                    env=env_base, capture_output=True, text=True, timeout=30,
                )
                self.assertEqual(r_dry.returncode, 0, (r_dry.stdout, r_dry.stderr))

                # Concurrent general-mode sandboxes (--mode=quick & --mode=sweep without --worker-pack) MUST ALSO conceal
                # staged worker auth dirs inside $STATE/.build/workers!
                gen_auth_sentinels = json.dumps([
                    str(sib_auth / "secret.txt"),
                    str(xpack_auth / "secret.txt"),
                    str(own_ac / "ok.txt"),
                    str(own_ah / "ok.txt"),
                ])
                for gen_mode in ("quick", "sweep"):
                    with self.subTest(general_auth_mask=gen_mode):
                        extra_g = ["--allow-high-load"] if gen_mode == "sweep" else []
                        r_ga = subprocess.run(
                            [str(self.WS / "scripts" / "sandbox.sh"), f"--mode={gen_mode}", *extra_g, "--",
                             "python3", "-B", "-c", check_sentinels_py, gen_auth_sentinels, ""],
                            env=env_base, capture_output=True, text=True, check=True,
                        )
                        self.assertIn("ALL_SENTINELS_CONCEALED", r_ga.stdout)

                # General-sandbox-first launch-order regression: start a general sandbox on a completely FRESH
                # HARNESS_STATE (no .build/workers yet), then stage worker credentials on the host while the
                # general sandbox is running -> late-staged credentials MUST stay invisible inside the sandbox!
                fresh_state = cstate_base / "fresh_state"
                fresh_state.mkdir(mode=0o700)
                ready_flag = fresh_state / "gen_ready.flag"
                go_flag = fresh_state / "gen_go.flag"
                late_secret = fresh_state / ".build" / "workers" / "late_pack" / "auth.late" / "secret.txt"
                p_gen_first = subprocess.Popen(
                    [
                        str(self.WS / "scripts" / "sandbox.sh"), "--mode=quick", "--",
                        "python3", "-B", "-c",
                        (
                            "import os, pathlib, time\n"
                            f"pathlib.Path({str(ready_flag)!r}).write_text('1')\n"
                            f"dl = time.time() + 8.0\n"
                            f"while time.time() < dl and not pathlib.Path({str(go_flag)!r}).is_file(): time.sleep(0.05)\n"
                            f"assert not os.path.exists({str(late_secret)!r}), 'LEAKED_LATE_CRED'\n"
                            "print('GEN_FIRST_CONCEALED')\n"
                        ),
                    ],
                    env={**env_base, "HARNESS_STATE": str(fresh_state)},
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                )
                try:
                    dl = time.time() + 8.0
                    while time.time() < dl and not ready_flag.is_file():
                        time.sleep(0.05)
                    self.assertTrue(ready_flag.is_file(), "General-first sandbox did not reach ready state")
                    late_secret.parent.mkdir(parents=True, mode=0o700, exist_ok=True)
                    late_secret.write_text("LATE_WORKER_SECRET")
                    go_flag.write_text("1")
                    out_gf, err_gf = p_gen_first.communicate(timeout=10)
                    self.assertEqual(p_gen_first.returncode, 0, (out_gf, err_gf))
                    self.assertIn("GEN_FIRST_CONCEALED", out_gf)
                finally:
                    if p_gen_first.poll() is None:
                        p_gen_first.kill()
                        p_gen_first.communicate(timeout=5)
                # Also verify absent standard roots do NOT crash bwrap!
                empty_home = cstate_base / "empty_home"
                empty_home.mkdir(mode=0o700)
                r_empty_h = subprocess.run(
                    [str(self.WS / "scripts" / "sandbox.sh"), "--mode=agent", "--worker-pack", pack, "--agent-config-dir", str(own_ac), "--",
                     "python3", "-B", "-c", "import os; print('EMPTY_HOME_OK', os.path.exists(os.environ['CLAUDE_CONFIG_DIR']))"],
                    env={**env_base, "HOME": str(empty_home)}, capture_output=True, text=True, check=True,
                )
                self.assertIn("EMPTY_HOME_OK True", r_empty_h.stdout)

                # 5. Real host `claude-da3` wrapper with fake `claude` behind it (decoy claude-da4 & claude-da never called),
                # verifying CLAUDE_CONFIG_DIR resolves to the staged folder, quota/error/missing failover, and empty-report rc!=0.
                real_da3_bin = shutil.which("claude-da3")
                self.assertTrue(real_da3_bin, "HostFlow requires claude-da3 in PATH")
                dummy_da3_home = cstate_base / "dummy_da3_home"
                dummy_da3_home.mkdir(mode=0o700, exist_ok=True)
                (dummy_da3_home / ".credentials.json").write_text('{"claudeAiOauth":{"accessToken":"dummy"}}', encoding="utf-8")
                (dummy_da3_home / "credentials.json").write_text('{"extra":"must_not_stage"}', encoding="utf-8")
                (dummy_da3_home / "auth.json").write_text('{"extra":"must_not_stage"}', encoding="utf-8")
                (dummy_da3_home / "history.jsonl").write_text("PRIVATE_HISTORY_MUST_NOT_STAGE\n", encoding="utf-8")

                fake_bin = pack_dir / ".fake_bin"
                fake_bin.mkdir(parents=True, exist_ok=True)
                trace_file = pack_dir / "reports" / "failover_trace.txt"
                args_file = pack_dir / "reports" / "claude_args.txt"
                cfg_dir_file = pack_dir / "reports" / "claude_cfg_dir.txt"
                os.symlink(real_da3_bin, fake_bin / "claude-da3")
                (fake_bin / "claude-da4").write_text(f"#!/usr/bin/env bash\necho DECOY_DA4 >> '{trace_file}'\nexit 99\n")
                (fake_bin / "claude-da").write_text(f"#!/usr/bin/env bash\necho DECOY_DA >> '{trace_file}'\nexit 99\n")
                (fake_bin / "claude").write_text(
                    "#!/usr/bin/env bash\n"
                    "set -euo pipefail\n"
                    f"echo claude >> '{trace_file}'\n"
                    f"printf '%s\\n' \"$*\" > '{args_file}'\n"
                    f"printf '%s\\n' \"${{CLAUDE_CONFIG_DIR:-}}\" > '{cfg_dir_file}'\n"
                    "python3 -B -c 'import os, sys; actual = sorted(os.listdir(os.environ[\"CLAUDE_CONFIG_DIR\"])); assert actual == [\".claude.json\", \".credentials.json\"], f\"unexpected staged files: {actual}\"'\n"
                    "echo 'DIRECT_CLAUDE_DA3_OK'\n"
                    "exit 0\n"
                )
                (fake_bin / "multicodex").write_text(
                    f"#!/usr/bin/env bash\necho multicodex >> '{trace_file}'\nOUT=''\nwhile [[ $# -gt 0 ]]; do if [[ \"$1\" == '-o' ]]; then OUT=\"$2\"; shift 2; else shift; fi; done\necho 'ASTRA_FALLBACK_REPORT' > \"$OUT\"\nexit 0\n"
                )
                for p in fake_bin.iterdir():
                    if not p.is_symlink():
                        p.chmod(p.stat().st_mode | stat.S_IXUSR)

                out_rep = pack_dir / "reports" / "slot5_out.md"
                staged_prefix = str(state / ".build" / "workers" / pack / "auth.")
                da3_env = {**env_base, "CLAUDE_DA3_HOME": str(dummy_da3_home), "PATH": f"{fake_bin}:/usr/bin:/bin"}
                r_dir = subprocess.run(
                    [str(self.WS / "scripts" / "run_phase1_worker.sh"), "--slot", "5", "--pack", pack, "--out", str(out_rep)],
                    env=da3_env,
                    capture_output=True, text=True, check=True,
                )
                self.assertIn("runner=claude-da3:opus-5.6-max", r_dir.stdout)
                self.assertEqual(trace_file.read_text().splitlines(), ["claude"])
                self.assertIn("--model claude-opus-5-6 --effort max", args_file.read_text())
                recorded_cfg = cfg_dir_file.read_text().strip()
                self.assertTrue(recorded_cfg.startswith(staged_prefix), f"Expected staged dir under {staged_prefix}, got {recorded_cfg}")
                self.assertNotEqual(recorded_cfg, str(dummy_da3_home))
                self.assertIn("DIRECT_CLAUDE_DA3_OK", out_rep.read_text())

                # 5b. Real claude-da3 -> fake claude hits quota AND ordinary non-zero failure -> both fall over cleanly to isolated multicodex!
                for cl_tag, cl_body in (
                    (
                        "claude_limit",
                        f"#!/usr/bin/env bash\nprintf '%s\\n' \"${{CLAUDE_CONFIG_DIR:-}}\" > '{cfg_dir_file}'\necho claude_limit >> '{trace_file}'\necho 'You have hit your limit'\nexit 0\n",
                    ),
                    (
                        "claude_err",
                        f"#!/usr/bin/env bash\nprintf '%s\\n' \"${{CLAUDE_CONFIG_DIR:-}}\" > '{cfg_dir_file}'\necho claude_err >> '{trace_file}'\necho 'transient error' >&2\nexit 1\n",
                    ),
                ):
                    with self.subTest(failover=cl_tag):
                        trace_file.unlink(missing_ok=True)
                        cfg_dir_file.unlink(missing_ok=True)
                        (fake_bin / "claude").write_text(cl_body)
                        (fake_bin / "claude").chmod(0o700)
                        r_fail = subprocess.run(
                            [str(self.WS / "scripts" / "run_phase1_worker.sh"), "--slot", "5", "--pack", pack, "--out", str(out_rep)],
                            env=da3_env,
                            capture_output=True, text=True, check=True,
                        )
                        self.assertIn("runner=multicodex:astra-6.3-ultra", r_fail.stdout)
                        self.assertEqual(trace_file.read_text().splitlines(), [cl_tag, "multicodex"])
                        self.assertTrue(cfg_dir_file.read_text().strip().startswith(staged_prefix))
                        self.assertIn("ASTRA_FALLBACK_REPORT", out_rep.read_text())

                # 5c. Missing claude-da3 binary (with decoy claude/claude-da4/claude-da present) -> falls over cleanly to multicodex!
                trace_file.unlink(missing_ok=True)
                fake_bin_nocl = pack_dir / ".fake_bin_nocl"
                fake_bin_nocl.mkdir(exist_ok=True)
                shutil.copy2(fake_bin / "multicodex", fake_bin_nocl / "multicodex")
                shutil.copy2(fake_bin / "claude-da4", fake_bin_nocl / "claude-da4")
                shutil.copy2(fake_bin / "claude-da", fake_bin_nocl / "claude-da")
                (fake_bin_nocl / "claude").write_text(f"#!/usr/bin/env bash\necho DECOY_CLAUDE >> '{trace_file}'\nexit 99\n")
                (fake_bin_nocl / "claude").chmod(0o700)
                r_nocl = subprocess.run(
                    [str(self.WS / "scripts" / "run_phase1_worker.sh"), "--slot", "5", "--pack", pack, "--out", str(out_rep)],
                    env={**env_base, "CLAUDE_DA3_HOME": str(dummy_da3_home), "PATH": f"{fake_bin_nocl}:/usr/bin:/bin"},
                    capture_output=True, text=True, check=True,
                )
                self.assertIn("runner=multicodex:astra-6.3-ultra", r_nocl.stdout)
                self.assertEqual(trace_file.read_text().splitlines(), ["multicodex"])

                # 5c2. Explicit --runner claude-da uses real claude-da wrapper with isolated CLAUDE_DA_HOME (never calls claude-da3 or multicodex).
                real_da_bin = shutil.which("claude-da")
                self.assertTrue(real_da_bin, "HostFlow requires claude-da in PATH")
                dummy_da_home = cstate_base / "dummy_da_home"
                dummy_da_home.mkdir(mode=0o700, exist_ok=True)
                (dummy_da_home / ".credentials.json").write_text('{"claudeAiOauth":{"accessToken":"dummy_da"}}', encoding="utf-8")
                (dummy_da_home / "history.jsonl").write_text("PRIVATE_DA_HISTORY\n", encoding="utf-8")
                fake_bin_da = pack_dir / ".fake_bin_da"
                fake_bin_da.mkdir(exist_ok=True)
                os.symlink(real_da_bin, fake_bin_da / "claude-da")
                (fake_bin_da / "claude-da3").write_text(f"#!/usr/bin/env bash\necho DECOY_DA3 >> '{trace_file}'\nexit 99\n")
                (fake_bin_da / "claude-da3").chmod(0o700)
                shutil.copy2(fake_bin / "multicodex", fake_bin_da / "multicodex")
                (fake_bin_da / "claude").write_text(
                    "#!/usr/bin/env bash\n"
                    "set -euo pipefail\n"
                    f"echo claude_da >> '{trace_file}'\n"
                    f"printf '%s\\n' \"${{CLAUDE_CONFIG_DIR:-}}\" > '{cfg_dir_file}'\n"
                    "python3 -B -c 'import os; actual = sorted(os.listdir(os.environ[\"CLAUDE_CONFIG_DIR\"])); assert actual == [\".claude.json\", \".credentials.json\"], f\"unexpected staged files: {actual}\"'\n"
                    "echo 'DIRECT_CLAUDE_DA_OK'\n"
                    "exit 0\n"
                )
                (fake_bin_da / "claude").chmod(0o700)
                trace_file.unlink(missing_ok=True)
                cfg_dir_file.unlink(missing_ok=True)
                r_da_host = subprocess.run(
                    [str(self.WS / "scripts" / "run_phase1_worker.sh"), "--slot", "5", "--pack", pack, "--runner", "claude-da", "--out", str(out_rep)],
                    env={**env_base, "CLAUDE_DA_HOME": str(dummy_da_home), "PATH": f"{fake_bin_da}:/usr/bin:/bin"},
                    capture_output=True, text=True, check=True,
                )
                self.assertIn("runner=claude-da:opus-5.6-max", r_da_host.stdout)
                self.assertEqual(trace_file.read_text().splitlines(), ["claude_da"])
                recorded_da_cfg = cfg_dir_file.read_text().strip()
                self.assertTrue(recorded_da_cfg.startswith(staged_prefix))
                self.assertNotEqual(recorded_da_cfg, str(dummy_da_home))
                self.assertIn("DIRECT_CLAUDE_DA_OK", out_rep.read_text())

                # 5c3. Explicit --runner claude uses isolated CLAUDE_HOME staging (only .claude.json and .credentials.json, never calls claude-da* or multicodex).
                dummy_def_home = cstate_base / "dummy_claude_home"
                dummy_def_home.mkdir(mode=0o700, exist_ok=True)
                (dummy_def_home / ".credentials.json").write_text('{"claudeAiOauth":{"accessToken":"dummy_def"}}', encoding="utf-8")
                (dummy_def_home / "history.jsonl").write_text("PRIVATE_DEF_HISTORY\n", encoding="utf-8")
                fake_bin_def = pack_dir / ".fake_bin_def"
                fake_bin_def.mkdir(exist_ok=True)
                (fake_bin_def / "claude-da").write_text(f"#!/usr/bin/env bash\necho DECOY_DA >> '{trace_file}'\nexit 99\n")
                (fake_bin_def / "claude-da").chmod(0o700)
                (fake_bin_def / "claude-da3").write_text(f"#!/usr/bin/env bash\necho DECOY_DA3 >> '{trace_file}'\nexit 99\n")
                (fake_bin_def / "claude-da3").chmod(0o700)
                shutil.copy2(fake_bin / "multicodex", fake_bin_def / "multicodex")
                (fake_bin_def / "claude").write_text(
                    "#!/usr/bin/env bash\n"
                    "set -euo pipefail\n"
                    f"echo claude_def >> '{trace_file}'\n"
                    f"printf '%s\\n' \"${{CLAUDE_CONFIG_DIR:-}}\" > '{cfg_dir_file}'\n"
                    "python3 -B -c 'import os; actual = sorted(os.listdir(os.environ[\"CLAUDE_CONFIG_DIR\"])); assert actual == [\".claude.json\", \".credentials.json\"], f\"unexpected staged files: {actual}\"'\n"
                    "echo 'DIRECT_CLAUDE_DEF_OK'\n"
                    "exit 0\n"
                )
                (fake_bin_def / "claude").chmod(0o700)
                trace_file.unlink(missing_ok=True)
                cfg_dir_file.unlink(missing_ok=True)
                r_def_host = subprocess.run(
                    [str(self.WS / "scripts" / "run_phase1_worker.sh"), "--slot", "5", "--pack", pack, "--runner", "claude", "--out", str(out_rep)],
                    env={**env_base, "CLAUDE_HOME": str(dummy_def_home), "PATH": f"{fake_bin_def}:/usr/bin:/bin"},
                    capture_output=True, text=True, check=True,
                )
                self.assertIn("runner=claude:opus-5.6-max", r_def_host.stdout)
                self.assertEqual(trace_file.read_text().splitlines(), ["claude_def"])
                recorded_def_cfg = cfg_dir_file.read_text().strip()
                self.assertTrue(recorded_def_cfg.startswith(staged_prefix))
                self.assertNotEqual(recorded_def_cfg, str(dummy_def_home))
                self.assertIn("DIRECT_CLAUDE_DEF_OK", out_rep.read_text())

                # 5d. Empty report on rc=0 must remove stale OUT_FILE and exit non-zero (never 0)!
                out_rep.write_text("STALE_OLD_REPORT")
                (fake_bin_nocl / "multicodex").write_text("#!/usr/bin/env bash\nexit 0\n")
                (fake_bin_nocl / "multicodex").chmod(0o700)
                r_empty = subprocess.run(
                    [str(self.WS / "scripts" / "run_phase1_worker.sh"), "--slot", "5", "--pack", pack, "--out", str(out_rep)],
                    env={**env_base, "PATH": f"{fake_bin_nocl}:/usr/bin:/bin"},
                    capture_output=True, text=True,
                )
                self.assertNotEqual(r_empty.returncode, 0)
                self.assertFalse(out_rep.exists() and out_rep.stat().st_size > 0)

                # 5e. Mandatory real `multicodex doctor --json` (100% ok) + `multicodex cli <profile> --version` against staged $ISO_HOME!
                real_mc_bin = shutil.which("multicodex")
                real_codex_bin = shutil.which("codex")
                real_mc_root = Path(os.environ.get("MULTICODEX_HOME") or str(Path.home() / "multicodex"))
                real_mc_cfg = real_mc_root / "config.json"
                self.assertTrue(real_mc_bin, "HostFlow requires multicodex in PATH")
                self.assertTrue(real_codex_bin, "HostFlow requires codex in PATH")
                self.assertTrue(real_mc_cfg.is_file(), f"HostFlow requires multicodex config at {real_mc_cfg}")
                self.assertTrue((Path.home() / ".local" / "libexec" / "multicodex").is_dir(), "HostFlow requires ~/.local/libexec/multicodex")
                real_profiles = sorted(json.loads(real_mc_cfg.read_text(encoding="utf-8")).get("profiles", {}).keys())
                self.assertTrue(real_profiles, "HostFlow requires at least one configured multicodex profile")
                prof_name = real_profiles[0]

                mc_git = pack_dir / "mc_git_probe"
                mc_git.mkdir(exist_ok=True)
                (mc_git / ".gitignore").write_text(
                    "\n".join([
                        ".env", ".env.*", ".codex/", ".multicodex/",
                        "**/multicodex/config.json", "**/multicodex/profiles/",
                        "**/.multicodex/config.json", "**/.multicodex/profiles/", "**/auth.json",
                    ]) + "\n",
                    encoding="utf-8",
                )
                subprocess.run(["git", "init", "-q"], cwd=mc_git, check=True)

                mc_probe_bin = pack_dir / ".mc_probe_bin"
                mc_probe_bin.mkdir(exist_ok=True)
                real_node_bin = shutil.which("node")
                for bname, bpath in (("codex", real_codex_bin), ("node", real_node_bin)):
                    if bpath and not (mc_probe_bin / bname).exists():
                        os.symlink(bpath, mc_probe_bin / bname)
                mc_report = pack_dir / "reports" / "mc_doctor_probe.json"
                (mc_probe_bin / "multicodex").write_text(
                    "#!/usr/bin/env bash\n"
                    "set -euo pipefail\n"
                    f"cd '{mc_git}'\n"
                    f"DOC=$('{real_mc_bin}' doctor --json --timeout 4s)\n"
                    f"VER=$('{real_mc_bin}' cli '{prof_name}' --version)\n"
                    f"python3 -B - \"$DOC\" \"$VER\" '{prof_name}' <<'PY'\n"
                    "import json, os, pathlib, sys\n"
                    "doc = json.loads(sys.argv[1])\n"
                    "ver = sys.argv[2].strip()\n"
                    "pname = sys.argv[3]\n"
                    "home = pathlib.Path(os.environ['HOME'])\n"
                    "def_toml = home / '.codex-da' / 'config.toml'\n"
                    "prof_toml = home / 'multicodex' / 'profiles' / pname / 'codex-home' / 'config.toml'\n"
                    "out = {\n"
                    "    'checks': [{'name': c.get('name'), 'status': c.get('status')} for c in doc.get('checks', [])],\n"
                    "    'ver': ver,\n"
                    "    'prof_is_symlink': prof_toml.is_symlink(),\n"
                    "    'prof_resolved': str(prof_toml.resolve()),\n"
                    "    'def_resolved': str(def_toml.resolve()),\n"
                    "    'def_content': def_toml.read_text(encoding='utf-8'),\n"
                    "    'prof_history_exists': (home / 'multicodex' / 'profiles' / pname / 'codex-home' / 'history.jsonl').exists(),\n"
                    "    'def_history_exists': (home / '.codex-da' / 'history.jsonl').exists(),\n"
                    "}\n"
                    f"pathlib.Path('{mc_report}').write_text(json.dumps(out), encoding='utf-8')\n"
                    "PY\n"
                    "OUT=''\n"
                    "while [[ $# -gt 0 ]]; do if [[ \"$1\" == '-o' ]]; then OUT=\"$2\"; shift 2; else shift; fi; done\n"
                    "echo 'MC_DOCTOR_PROBE_OK' > \"$OUT\"\n",
                    encoding="utf-8",
                )
                (mc_probe_bin / "multicodex").chmod(0o700)
                r_mc = subprocess.run(
                    [str(self.WS / "scripts" / "run_phase1_worker.sh"), "--slot", "5", "--pack", pack, "--out", str(out_rep)],
                    env={
                        **env_base,
                        "PATH": f"{mc_probe_bin}:/usr/local/bin:/usr/bin:/bin",
                    },
                    capture_output=True, text=True, check=True,
                )
                self.assertIn("runner=multicodex:astra-6.3-ultra", r_mc.stdout)
                probe_res = json.loads(mc_report.read_text(encoding="utf-8"))
                checks = probe_res["checks"]
                self.assertGreater(len(checks), 0)
                bad_checks = [c for c in checks if c.get("status") != "ok"]
                self.assertEqual(bad_checks, [], f"Non-ok multicodex doctor checks: {bad_checks}")
                self.assertTrue(probe_res["ver"], "Expected non-empty multicodex cli --version")
                self.assertTrue(probe_res["prof_is_symlink"])
                self.assertEqual(probe_res["prof_resolved"], probe_res["def_resolved"])
                self.assertEqual(probe_res["def_content"], 'cli_auth_credentials_store = "file"\n')
                self.assertFalse(probe_res["prof_history_exists"])
                self.assertFalse(probe_res["def_history_exists"])

                # 6. Stage-2 post-lock code-drift check (exit 45) & clean temp-repo Stage-2 end-to-end proof
                r_drift = subprocess.run(
                    [str(self.WS / "scripts" / "sandbox.sh"), "--mode=sweep", "--allow-high-load",
                     "--worker-pack", pack, "--code-version", "0" * 40, "--", "true"],
                    env=env_base, capture_output=True, text=True,
                )
                self.assertEqual(r_drift.returncode, 45)
                self.assertIn("BLOCKED_CODE_DRIFT", r_drift.stderr)

                mini_ws = tdp / "mini_ws"
                self._prepare_checkout(mini_ws, state)
                mini_pack = mini_ws / "packs" / "hostflow_stage2"
                (mini_pack / "ledger").mkdir(parents=True)
                (mini_pack / "reports").mkdir(parents=True)
                (mini_pack / "probe_study.py").write_text(
                    "import os, pathlib\n"
                    "from harness import stats\n"
                    "pdir = pathlib.Path(__file__).resolve().parent\n"
                    "(pdir / 'reports' / 'study_env.txt').write_text("
                    "f\"{os.environ.get('HARNESS_STUDY_S','')}|{os.environ.get('HARNESS_RESERVATION_ID','')}\")\n"
                    "tl = stats.TrialLedger(path=pdir / 'ledger' / 'trials.jsonl')\n"
                    "tl.seed_prior_trials({})\n"
                    "tid = tl.preregister('s_probe', 'arm1', {'k': 1}, 'unadj_dev', os.environ['HARNESS_CODE_VERSION'])\n"
                    "tl.complete(tid, {'ok': True}, 'KEEP')\n"
                )
                (mini_pack / "freeze_study.py").write_text(
                    "import os, pathlib, time\n"
                    "from harness import stats\n"
                    "pdir = pathlib.Path(__file__).resolve().parent\n"
                    "tf = pdir / 'reports' / 'freeze_ticks.txt'\n"
                    "for i in range(1, 26):\n"
                    "    tf.write_text(str(i))\n"
                    "    time.sleep(0.1)\n"
                    "tl = stats.TrialLedger(path=pdir / 'ledger' / 'trials.jsonl')\n"
                    "tid = tl.preregister('s_freeze', 'arm1', {'k': 3}, 'unadj_dev', os.environ['HARNESS_CODE_VERSION'])\n"
                    "tl.complete(tid, {'ok': True}, 'KEEP')\n"
                )
                (mini_pack / "sleep_study.py").write_text(
                    "import pathlib, time\n"
                    "pathlib.Path(__file__).resolve().parent.joinpath('reports', 'sleep_started.flag').write_text('1')\n"
                    "time.sleep(30)\n"
                )
                self._commit_checkout(mini_ws)

                # 6a. Headroom admission rejections (exit 46 memory & exit 42 disk) with --allow-high-load MUST NOT burn study_s or mutate registry!
                reg_host = registry.Phase1Registry(state / "registry" / "phase1_lucid_mnq.jsonl")
                pre_chain_head = reg_host.verify_chain()
                pre_row_count = len([ln for ln in reg_host.path.read_text().splitlines() if ln.strip()])
                r_no_burn_mem = subprocess.run(
                    [str(mini_ws / "scripts" / "run_phase1_worker.sh"), "--slot", "5", "--pack", "hostflow_stage2",
                     "--study-script", "probe_study.py", "--mechanism", "hostflow_probe_mech", "--params-json", '{"k":1}'],
                    env={**env_base, "HARNESS_MEMINFO_PATH": str(mem_low)},
                    capture_output=True, text=True,
                )
                self.assertEqual(r_no_burn_mem.returncode, 46)
                self.assertEqual(reg_host.verify_chain(), pre_chain_head)
                self.assertEqual(len([ln for ln in reg_host.path.read_text().splitlines() if ln.strip()]), pre_row_count)
                self.assertEqual(reg_host.status()["next_s"], 4)
                self.assertEqual(reg_host.status()["open_reservations"], [])

                r_no_burn_disk = subprocess.run(
                    [str(mini_ws / "scripts" / "run_phase1_worker.sh"), "--slot", "5", "--pack", "hostflow_stage2",
                     "--study-script", "probe_study.py", "--mechanism", "hostflow_probe_mech", "--params-json", '{"k":1}'],
                    env={**env_base, "HARNESS_MIN_DISK_FREE_GIB": "999999"},
                    capture_output=True, text=True,
                )
                self.assertEqual(r_no_burn_disk.returncode, 42)
                self.assertEqual(reg_host.verify_chain(), pre_chain_head)
                self.assertEqual(len([ln for ln in reg_host.path.read_text().splitlines() if ln.strip()]), pre_row_count)
                self.assertEqual(reg_host.status()["next_s"], 4)
                self.assertEqual(reg_host.status()["open_reservations"], [])

                # 6b. Exact equality admission (MemAvailable == HARNESS_MIN_MEM_AVAIL_GIB == 8.0 GiB) reserves s=4 & completes!
                subprocess.run(
                    [str(mini_ws / "scripts" / "run_phase1_worker.sh"), "--slot", "5", "--pack", "hostflow_stage2",
                     "--study-script", "probe_study.py", "--mechanism", "hostflow_probe_mech", "--params-json", '{"k":1}'],
                    env={**env_base, "HARNESS_MEMINFO_PATH": str(mem_exact)},
                    capture_output=True, text=True, check=True,
                )
                env_txt = (mini_pack / "reports" / "study_env.txt").read_text().strip()
                self.assertTrue(env_txt.startswith("4|p1s0004-"), f"Unexpected study env: {env_txt}")
                reg_rows = [json.loads(ln) for ln in reg_host.path.read_text().splitlines() if ln.strip()]
                res_row = [r for r in reg_rows if r.get("event") == "RESERVE"][0]
                self.assertEqual(
                    res_row["dataset_hashes"],
                    {k: v for k, v in dataset_hashes.items() if k.startswith("mnq_")},
                )
                self.assertEqual(reg_host.status()["open_reservations"], [])
                self.assertEqual(reg_host.status()["next_s"], 5)

                # 6c. Duplicate (mechanism, params) on a second worker must be rejected!
                r_dup = subprocess.run(
                    [str(mini_ws / "scripts" / "run_phase1_worker.sh"), "--slot", "6", "--pack", "hostflow_stage2",
                     "--study-script", "probe_study.py", "--mechanism", "hostflow_probe_mech", "--params-json", '{"k":1}'],
                    env=env_base, capture_output=True, text=True,
                )
                self.assertNotEqual(r_dup.returncode, 0)
                self.assertIn("Duplicate cell", r_dup.stderr)

                # 6d. Live in-place freeze/thaw E2E test: uniquely match our launched PID's scope, freeze, verify pause, thaw & finish!
                dyn_mem = tdp / "meminfo_dyn"
                dyn_mem.write_text("MemTotal:       33554432 kB\nMemAvailable:   16777216 kB\n", encoding="utf-8")
                p_frz = subprocess.Popen(
                    [str(mini_ws / "scripts" / "run_phase1_worker.sh"), "--slot", "6", "--pack", "hostflow_stage2",
                     "--study-script", "freeze_study.py", "--mechanism", "hostflow_freeze_mech", "--params-json", '{"k":3}'],
                    env={**env_base, "HARNESS_MEMINFO_PATH": str(dyn_mem), "HARNESS_HEADROOM_POLL_SEC": "0.2"},
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                )
                frz_unit = None
                try:
                    tick_file = mini_pack / "reports" / "freeze_ticks.txt"
                    dl = time.time() + 15.0
                    while time.time() < dl and (not tick_file.is_file() or int(tick_file.read_text().strip() or "0") < 2):
                        time.sleep(0.05)
                    self.assertTrue(tick_file.is_file(), "freeze_study did not start ticking")
                    u_out = subprocess.check_output(
                        ["systemctl", "--user", "list-units", "--type=scope", "--state=running", "--no-legend",
                         f"ats-harness-sweep-{p_frz.pid}-*.scope"],
                        text=True,
                    )
                    frz_units = [ln.split()[0] for ln in u_out.splitlines() if ln.strip()]
                    self.assertEqual(len(frz_units), 1, f"Expected unique scope for pid {p_frz.pid}, got: {u_out!r}")
                    frz_unit = frz_units[0]
                    dyn_mem.write_text("MemTotal:       33554432 kB\nMemAvailable:    2097152 kB\n", encoding="utf-8")
                    dl = time.time() + 10.0
                    fstate = ""
                    while time.time() < dl:
                        fstate = subprocess.check_output(
                            ["systemctl", "--user", "show", "-p", "FreezerState", "--value", frz_unit], text=True
                        ).strip()
                        if fstate == "frozen":
                            break
                        time.sleep(0.1)
                    self.assertEqual(fstate, "frozen", f"Scope {frz_unit} failed to freeze")
                    t_frozen = int(tick_file.read_text().strip())
                    time.sleep(0.6)
                    self.assertEqual(int(tick_file.read_text().strip()), t_frozen, "Ticks advanced while scope frozen!")
                    # Restore MemAvailable -> explicitly observe FreezerState == running before finishing cleanly.
                    dyn_mem.write_text("MemTotal:       33554432 kB\nMemAvailable:   16777216 kB\n", encoding="utf-8")
                    dl = time.time() + 10.0
                    fstate2 = ""
                    while time.time() < dl and p_frz.poll() is None:
                        fstate2 = subprocess.check_output(
                            ["systemctl", "--user", "show", "-p", "FreezerState", "--value", frz_unit], text=True
                        ).strip()
                        if fstate2 == "running":
                            break
                        time.sleep(0.05)
                    self.assertEqual(fstate2, "running", f"Scope {frz_unit} did not report FreezerState=running after thaw")
                    out_frz, err_frz = p_frz.communicate(timeout=20)
                    self.assertEqual(p_frz.returncode, 0, (out_frz, err_frz))
                finally:
                    if frz_unit:
                        subprocess.run(["systemctl", "--user", "thaw", frz_unit], capture_output=True)
                    if p_frz.poll() is None:
                        p_frz.terminate()
                        try:
                            p_frz.communicate(timeout=15)
                        except subprocess.TimeoutExpired:
                            p_frz.kill()
                            p_frz.communicate(timeout=10)
                self.assertEqual(int(tick_file.read_text().strip()), 25)
                self.assertEqual(reg_host.status()["open_reservations"], [])
                self.assertEqual(reg_host.status()["next_s"], 6)

                # 6e. SIGTERM-while-frozen E2E test: uniquely match our launched PID's scope, freeze, SIGTERM while frozen -> thaws, exits 143!
                dyn_mem.write_text("MemTotal:       33554432 kB\nMemAvailable:   16777216 kB\n", encoding="utf-8")
                p_sig = subprocess.Popen(
                    [str(mini_ws / "scripts" / "run_phase1_worker.sh"), "--slot", "7", "--pack", "hostflow_stage2",
                     "--study-script", "sleep_study.py", "--mechanism", "hostflow_sigterm_mech", "--params-json", '{"k":2}'],
                    env={**env_base, "HARNESS_MEMINFO_PATH": str(dyn_mem), "HARNESS_HEADROOM_POLL_SEC": "0.2"},
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                )
                sig_unit = None
                try:
                    deadline = time.time() + 15.0
                    started_flag = mini_pack / "reports" / "sleep_started.flag"
                    while time.time() < deadline and not started_flag.is_file():
                        time.sleep(0.05)
                    self.assertTrue(started_flag.is_file(), "Expected sleep_study to start before freeze+SIGTERM")
                    self.assertTrue(reg_host.status()["open_reservations"], "Expected open reservation before SIGTERM")
                    u_out2 = subprocess.check_output(
                        ["systemctl", "--user", "list-units", "--type=scope", "--state=running", "--no-legend",
                         f"ats-harness-sweep-{p_sig.pid}-*.scope"],
                        text=True,
                    )
                    sig_units = [ln.split()[0] for ln in u_out2.splitlines() if ln.strip()]
                    self.assertEqual(len(sig_units), 1, f"Expected unique scope for pid {p_sig.pid}, got: {u_out2!r}")
                    sig_unit = sig_units[0]
                    dyn_mem.write_text("MemTotal:       33554432 kB\nMemAvailable:    2097152 kB\n", encoding="utf-8")
                    dl = time.time() + 10.0
                    sstate = ""
                    while time.time() < dl:
                        sstate = subprocess.check_output(
                            ["systemctl", "--user", "show", "-p", "FreezerState", "--value", sig_unit], text=True
                        ).strip()
                        if sstate == "frozen":
                            break
                        time.sleep(0.1)
                    self.assertEqual(sstate, "frozen", f"Scope {sig_unit} failed to freeze before SIGTERM")
                    p_sig.terminate()
                    p_sig.communicate(timeout=15)
                finally:
                    if sig_unit:
                        subprocess.run(["systemctl", "--user", "thaw", sig_unit], capture_output=True)
                    if p_sig.poll() is None:
                        p_sig.kill()
                        p_sig.communicate(timeout=10)
                self.assertEqual(p_sig.returncode, 143)
                self.assertEqual(reg_host.status()["open_reservations"], [])

                # Real sandbox.sh Stage-1 Antigravity Neon isolation, stream-json protocol, and headroom gating.
                agy_host_root = cstate_base / "custom_agy_home"
                (agy_host_root / "conversations").mkdir(parents=True, exist_ok=True)
                (agy_host_root / "antigravity-oauth-token").write_text("SYNTHETIC_AGY_TOKEN", encoding="utf-8")
                (agy_host_root / "installation_id").write_text("synth-install-id", encoding="utf-8")
                (agy_host_root / "history.jsonl").write_text("HOST_SECRET_HISTORY\n", encoding="utf-8")
                (agy_host_root / "conversations" / "priv.json").write_text("HOST_SECRET_CONV\n", encoding="utf-8")

                agy_bin = pack_dir / ".fake_agy_bin"
                agy_bin.mkdir(exist_ok=True)
                agy_args_log = pack_dir / "reports" / "agy_args.txt"
                agy_prompt_log = pack_dir / "reports" / "agy_prompt.txt"
                agy_check_log = pack_dir / "reports" / "agy_check.json"
                (agy_bin / "agy").write_text(
                    "#!/usr/bin/env bash\n"
                    "set -euo pipefail\n"
                    f"printf '%s\\n' \"$*\" > '{agy_args_log}'\n"
                    "python3 -B -c \""
                    "import json, os, pathlib, stat, sys; "
                    "host_agy, prompt_out, check_out = map(pathlib.Path, sys.argv[1:4]); "
                    "msg = json.loads(sys.stdin.read().strip()); "
                    "assert msg['event'] == 'user' and isinstance(msg['message']['content'], str); "
                    "prompt_out.write_text(msg['message']['content'], encoding='utf-8'); "
                    "cli_dir = pathlib.Path(os.environ['HOME']) / '.gemini' / 'antigravity-cli'; "
                    "files = sorted(p.name for p in cli_dir.iterdir()); "
                    "assert set(files) <= {'antigravity-oauth-token', 'installation_id'} and 'antigravity-oauth-token' in files, f'unexpected files: {files}'; "
                    "assert (cli_dir / 'antigravity-oauth-token').read_text() == 'SYNTHETIC_AGY_TOKEN'; "
                    "assert all(stat.S_IMODE((cli_dir / fn).stat().st_mode) == 0o600 for fn in files); "
                    "assert not (host_agy / 'history.jsonl').exists(), 'custom AGY_HOME leaked!'; "
                    "assert not (host_agy / 'conversations' / 'priv.json').exists(), 'custom AGY_HOME conv leaked!'; "
                    "check_out.write_text(json.dumps({'files': files, 'home': os.environ['HOME']}), encoding='utf-8'); "
                    "print(json.dumps({'event': 'init', 'init': {'model': 'gemini-4-neon-xhigh'}})); "
                    "print(json.dumps({'event': 'result', 'result': {'status': 'SUCCESS', 'response': 'AGY_CLEAN_RESPONSE\\n'}}))"
                    f"\" '{agy_host_root}' '{agy_prompt_log}' '{agy_check_log}'\n",
                    encoding="utf-8",
                )
                (agy_bin / "agy").chmod(0o700)

                agy_prompt = Path(td) / "agy_marker_prompt.md"
                agy_prompt.write_text("SYNTHETIC_PROMPT_MARKER_9912\nline2\n", encoding="utf-8")
                agy_out = pack_dir / "reports" / "slot12_agy.md"
                agy_env = {
                    **env_base,
                    "AGY_HOME": str(agy_host_root),
                    "PATH": f"{agy_bin}:/usr/bin:/bin",
                    "HARNESS_MEMINFO_PATH": str(mem_high),
                }
                r_agy = subprocess.run(
                    [str(self.WS / "scripts" / "run_phase1_worker.sh"),
                     "--slot", "12", "--pack", pack, "--runner", "agy-neon-xhigh",
                     "--min-mem-gib", "12", "--prompt-file", str(agy_prompt), "--out", str(agy_out)],
                    env=agy_env, capture_output=True, text=True, check=True,
                )
                self.assertIn("PHASE1_WORKER_OK slot=12 role=DEEPER", r_agy.stdout)
                self.assertIn("runner=agy:gemini-4-neon-xhigh", r_agy.stdout)
                self.assertEqual(agy_out.read_text(encoding="utf-8"), "AGY_CLEAN_RESPONSE\n")
                self.assertEqual(agy_prompt_log.read_text(encoding="utf-8"), "SYNTHETIC_PROMPT_MARKER_9912\nline2\n")
                args_txt = agy_args_log.read_text(encoding="utf-8")
                self.assertIn("--no-server", args_txt)
                self.assertIn("--model gemini-4-neon-xhigh --effort xhigh", args_txt)
                self.assertIn("--input-format stream-json --output-format stream-json", args_txt)
                self.assertNotIn("SYNTHETIC_PROMPT_MARKER_9912", args_txt)
                chk = json.loads(agy_check_log.read_text(encoding="utf-8"))
                self.assertEqual(chk["files"], ["antigravity-oauth-token", "installation_id"])
                staged_agy_home = Path(chk["home"])
                self.assertTrue(str(staged_agy_home).startswith(staged_prefix))
                self.assertFalse(staged_agy_home.exists())
                self.assertFalse(staged_agy_home.parent.exists(), "AUTH_TMP parent directory survived exit")

                # Optional installation_id absent still succeeds cleanly with custom AGY_HOME decoys still masked.
                (agy_host_root / "installation_id").unlink()
                r_tok_only = subprocess.run(
                    [str(self.WS / "scripts" / "run_phase1_worker.sh"),
                     "--slot", "12", "--pack", pack, "--runner=agy-neon-xhigh",
                     "--prompt-file", str(agy_prompt), "--out", str(agy_out)],
                    env=agy_env, capture_output=True, text=True, check=True,
                )
                self.assertIn("runner=agy:gemini-4-neon-xhigh", r_tok_only.stdout)
                self.assertEqual(json.loads(agy_check_log.read_text(encoding="utf-8"))["files"], ["antigravity-oauth-token"])

                empty_agy = cstate_base / "empty_agy_home"
                empty_agy.mkdir(exist_ok=True)
                agy_out.write_text("STALE_AGY_REPORT", encoding="utf-8")
                r_notok = subprocess.run(
                    [str(self.WS / "scripts" / "run_phase1_worker.sh"),
                     "--slot", "12", "--pack", pack, "--runner=agy-neon-xhigh",
                     "--prompt-file", str(agy_prompt), "--out", str(agy_out)],
                    env={**agy_env, "AGY_HOME": str(empty_agy)}, capture_output=True, text=True,
                )
                self.assertNotEqual(r_notok.returncode, 0)
                self.assertIn("missing antigravity-oauth-token", r_notok.stderr)
                self.assertFalse(agy_out.exists())

                for bad_tag, out_lines, err_line in (
                    ("error_status", ['{"event":"result","result":{"status":"ERROR","response":"bad","error":"boom"}}'], ""),
                    ("quota_resp", ['{"event":"result","result":{"status":"SUCCESS","response":"You have exceeded your current quota."}}'], ""),
                    ("quota_err_field", ['{"event":"result","result":{"status":"SUCCESS","response":"ok","error":"Your quota has been exhausted."}}'], ""),
                    ("quota_stderr", ['{"event":"result","result":{"status":"SUCCESS","response":"ok"}}'], "Rate-limit exceeded. Please retry."),
                    ("empty_resp", ['{"event":"result","result":{"status":"SUCCESS","response":"   "}}'], ""),
                    ("trailing_error", ['{"event":"result","result":{"status":"SUCCESS","response":"earlier"}}', '{"event":"error","error":"aborted"}'], ""),
                ):
                    with self.subTest(agy_fail=bad_tag):
                        agy_out.write_text("STALE_AGY_REPORT", encoding="utf-8")
                        body = "\n".join(f"printf '%s\\n' '{ln}'" for ln in out_lines)
                        err_cmd = f"printf '%s\\n' '{err_line}' >&2" if err_line else ""
                        (agy_bin / "agy").write_text(f"#!/usr/bin/env bash\ncat >/dev/null\n{body}\n{err_cmd}\n", encoding="utf-8")
                        (agy_bin / "agy").chmod(0o700)
                        r_bad = subprocess.run(
                            [str(self.WS / "scripts" / "run_phase1_worker.sh"),
                             "--slot", "12", "--pack", pack, "--runner", "agy-neon-xhigh",
                             "--prompt-file", str(agy_prompt), "--out", str(agy_out)],
                            env=agy_env, capture_output=True, text=True,
                        )
                        self.assertNotEqual(r_bad.returncode, 0)
                        self.assertFalse(agy_out.exists())

                # Distinct 10 GiB vs 12 GiB meminfo proves --min-mem-gib 12 overrides the 8 GiB sweep default.
                mem_exact_12 = Path(td) / "mem_exact_12"
                mem_exact_12.write_text("MemTotal:       33554432 kB\nMemAvailable:   12582912 kB\n", encoding="utf-8")
                mem_mid_10 = Path(td) / "mem_mid_10"
                mem_mid_10.write_text("MemTotal:       33554432 kB\nMemAvailable:   10485760 kB\n", encoding="utf-8")
                trace_file.unlink(missing_ok=True)
                (fake_bin / "claude").write_text(f"#!/usr/bin/env bash\necho claude_exit2 >> '{trace_file}'\nexit 2\n", encoding="utf-8")
                (fake_bin / "claude").chmod(0o700)
                (fake_bin / "multicodex").write_text(
                    f"#!/usr/bin/env bash\necho multicodex_ok >> '{trace_file}'\nOUT=''\nwhile [[ $# -gt 0 ]]; do if [[ \"$1\" == '-o' ]]; then OUT=\"$2\"; shift 2; else shift; fi; done\necho 'FALLBACK_AFTER_EXIT2' > \"$OUT\"\nexit 0\n",
                    encoding="utf-8",
                )
                (fake_bin / "multicodex").chmod(0o700)
                # Genuine provider exit 2 in auto mode still triggers multicodex failover; exact equality passes.
                r_p2 = subprocess.run(
                    [str(self.WS / "scripts" / "run_phase1_worker.sh"), "--slot", "5", "--pack", pack,
                     "--min-mem-gib", "12", "--out", str(out_rep)],
                    env={**da3_env, "HARNESS_MEMINFO_PATH": str(mem_exact_12)}, capture_output=True, text=True, check=True,
                )
                self.assertIn("runner=multicodex:astra-6.3-ultra", r_p2.stdout)
                self.assertEqual(trace_file.read_text().splitlines(), ["claude_exit2", "multicodex_ok"])

                for tag, extra_env, exp_rc, needle in (
                    ("mem_10_lt_12", {"HARNESS_MEMINFO_PATH": str(mem_mid_10)}, 46, "BLOCKED_MEMORY_HEADROOM"),
                    ("mem_missing", {"HARNESS_MEMINFO_PATH": str(Path(td) / "no_such_meminfo")}, 46, "BLOCKED_MEMORY_HEADROOM"),
                    ("disk_low", {"HARNESS_MEMINFO_PATH": str(mem_exact_12), "HARNESS_MIN_DISK_FREE_GIB": "999999"}, 42, "BLOCKED_DISK_HEADROOM"),
                ):
                    with self.subTest(stage1_refusal=tag):
                        trace_file.unlink(missing_ok=True)
                        out_rep.write_text("STALE_MEM_OUT", encoding="utf-8")
                        r_ref = subprocess.run(
                            [str(self.WS / "scripts" / "run_phase1_worker.sh"), "--slot", "5", "--pack", pack,
                             "--min-mem-gib", "12", "--out", str(out_rep)],
                            env={**da3_env, **extra_env}, capture_output=True, text=True,
                        )
                        self.assertEqual(r_ref.returncode, exp_rc, (tag, r_ref.stdout, r_ref.stderr))
                        self.assertIn(needle, r_ref.stderr)
                        self.assertFalse(trace_file.exists())
                        self.assertFalse(out_rep.exists())

                r_inv2 = subprocess.run(
                    [str(self.WS / "scripts" / "run_phase1_worker.sh"), "--slot", "5", "--pack", pack, "--out", str(out_rep)],
                    env={**da3_env, "HARNESS_AGENT_MIN_MEM_GIB": "not_a_number"}, capture_output=True, text=True,
                )
                self.assertEqual(r_inv2.returncode, 2, (r_inv2.stdout, r_inv2.stderr))
                self.assertIn("HARNESS_MIN_MEM_AVAIL_GIB", r_inv2.stderr)
                self.assertFalse(trace_file.exists())

                next_before_s2_mem = reg_host.status()["next_s"]
                r_s2_mem = subprocess.run(
                    [str(mini_ws / "scripts" / "run_phase1_worker.sh"), "--slot", "12", "--pack", "hostflow_stage2",
                     "--min-mem-gib", "16", "--study-script", "sleep_study.py",
                     "--mechanism", "hostflow_mem16_mech", "--params-json", '{"k":99}'],
                    env={**env_base, "HARNESS_MEMINFO_PATH": str(mem_exact_12)}, capture_output=True, text=True,
                )
                self.assertEqual(r_s2_mem.returncode, 46, (r_s2_mem.stdout, r_s2_mem.stderr))
                self.assertIn("BLOCKED_MEMORY_HEADROOM", r_s2_mem.stderr)
                self.assertEqual(reg_host.status()["next_s"], next_before_s2_mem)
        finally:
            shutil.rmtree(pack_dir, ignore_errors=True)
            shutil.rmtree(sibling_dir, ignore_errors=True)
            shutil.rmtree(cstate_base, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
