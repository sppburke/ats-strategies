"""Clean-checkout portable tests for harness.shadow_forward and tbbo.summarize_qualified_forward_drift."""
from __future__ import annotations

import contextlib
from datetime import date, datetime, timedelta, timezone
import io
import json
import multiprocessing
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

HARNESS_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = HARNESS_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from harness import data, fleet_sim, instruments, lucid_bridge, shadow_forward, signals, studies, tbbo

STUDY13_RES = (
    HARNESS_ROOT
    / "packs"
    / "phase1_s13_lucid_mnq_p1cap_minreq_plateau"
    / "reports"
    / "reservation.json"
)
START_DATE = "2027-01-04"
PRE_OPEN_UTC = datetime(2027, 1, 3, 22, 59, 0, tzinfo=timezone.utc)


def _eligible_dates_before(cal: instruments.CalendarSpec, before_date: str, count: int) -> list[str]:
    out: list[str] = []
    cur = date.fromisoformat(before_date) - timedelta(days=1)
    while len(out) < count:
        ds = cur.isoformat()
        if cur.weekday() < 5 and ds not in cal.full_holidays:
            out.append(ds)
        cur -= timedelta(days=1)
    out.reverse()
    return out


def _bar_stamps_ct(trading_date: str, minutes: np.ndarray) -> np.ndarray:
    base = np.datetime64(f"{trading_date}T00:00:00", "s")
    return base + (minutes.astype(np.int64) - 420) * np.timedelta64(60, "s")


def _session_bars(
    trading_date: str,
    end_m: int,
    *,
    mode: str,
    day_idx: int = 0,
    max_minute: int | None = None,
    price_bump: float = 0.0,
) -> pd.DataFrame:
    """Build compact valid MNQ close-stamped bars for one trading date."""
    if end_m >= data.LAST_M:
        mins = np.concatenate(([1, 61], np.arange(931, 1321), [1380]))
    else:
        mins = np.concatenate(([1, 61], np.arange(931, end_m + 1)))
    if max_minute is not None:
        mins = mins[mins <= max_minute]

    n = mins.size
    base = 20000.0 + price_bump
    o = np.full(n, base + 10.0, dtype=np.float64)
    h = np.full(n, base + 15.0, dtype=np.float64)
    l = np.full(n, base + 5.0, dtype=np.float64)
    c = np.full(n, base + 10.0, dtype=np.float64)
    v = np.full(n, 100.0, dtype=np.float64)

    # Opening range 931..945 sets width = 20.0 (or 22.0 on every 5th warm-up day for non-degenerate quartiles).
    width = 22.0 if (mode == "warmup" and day_idx % 5 == 0) else 20.0
    m_to_pos = {int(m): i for i, m in enumerate(mins)}
    if 931 in m_to_pos:
        p = m_to_pos[931]
        o[p], h[p], l[p], c[p] = base + 5.0, base + width, base, base + 10.0
    if 945 in m_to_pos:
        p = m_to_pos[945]
        o[p], h[p], l[p], c[p] = base + 10.0, base + width, base + 5.0, base + 15.0

    # Yardstick range ~120 pts on warm-up and forward days so VORB stop (25 pts) fits well inside 0.30 * yard.
    if 1200 in m_to_pos and mode == "warmup":
        p = m_to_pos[1200]
        h[p], l[p] = base + 80.0, base - 40.0

    if mode in ("win", "loss", "weak") and end_m >= data.LAST_M:
        if 960 in m_to_pos:
            p = m_to_pos[960]
            o[p], h[p], l[p], c[p] = base + 15.0, base + 30.0, base + 5.0, base + 30.0
        if 961 in m_to_pos:
            p = m_to_pos[961]
            if mode == "win":
                o[p], h[p], l[p], c[p] = base + 30.0, base + 120.0, base + 29.0, base + 110.0
            elif mode == "loss":
                o[p], h[p], l[p], c[p] = base + 30.0, base + 31.0, base - 20.0, base - 10.0
            else:
                # Weak edge: small move that hits stop on adverse days and barely breaks even on timed exit.
                o[p], h[p], l[p], c[p] = base + 30.0, base + 32.0, base + 28.0, base + 30.5
        if 1096 in m_to_pos and mode == "weak":
            p = m_to_pos[1096]
            o[p], h[p], l[p], c[p] = base + 30.25, base + 31.0, base + 29.5, base + 30.25

    return pd.DataFrame({
        "time": pd.to_datetime(_bar_stamps_ct(trading_date, mins)),
        "open": o,
        "high": h,
        "low": l,
        "close": c,
        "volume": v,
    })


def _build_fixture_bars(
    cal: instruments.CalendarSpec,
    *,
    warmup_count: int = 126,
    forward_count: int = 130,
    start_date: str = START_DATE,
    pattern: str = "winning",
    append_tail_bars: int = 0,
    append_partial_1515: bool = False,
    drop_forward_idx: int | None = None,
    append_2028_day: bool = False,
    mutate_forward_idx: int | None = None,
) -> tuple[pd.DataFrame, list[str]]:
    warm_dates = _eligible_dates_before(cal, start_date, warmup_count)
    fwd_all = shadow_forward._eligible_calendar_sessions(cal, start_date)
    fwd_dates = fwd_all[:forward_count]

    frames: list[pd.DataFrame] = []
    for i, d in enumerate(warm_dates):
        frames.append(_session_bars(d, cal.session_end(d), mode="warmup", day_idx=i))

    for i, d in enumerate(fwd_dates):
        if drop_forward_idx is not None and i == drop_forward_idx:
            continue
        if pattern == "winning":
            # Rhythmic winners with periodic single losses so evaluations pass and funded accounts earn clean payouts.
            mode = "loss" if (i > 5 and i % 7 == 0) else "win"
        elif pattern == "losing":
            mode = "loss"
        else:
            mode = "weak"
        bump = 1.0 if (mutate_forward_idx is not None and i == mutate_forward_idx) else 0.0
        frames.append(_session_bars(d, cal.session_end(d), mode=mode, day_idx=i, price_bump=bump))

    next_date = fwd_all[forward_count] if forward_count < len(fwd_all) else None
    if append_tail_bars > 0 and next_date is not None:
        mins = np.arange(1, append_tail_bars + 1, dtype=np.int64)
        frames.append(pd.DataFrame({
            "time": pd.to_datetime(_bar_stamps_ct(next_date, mins)),
            "open": 20010.0, "high": 20012.0, "low": 20008.0, "close": 20010.0, "volume": 50.0,
        }))
    if append_partial_1515 and next_date is not None:
        frames.append(_session_bars(next_date, cal.session_end(next_date), mode="win", max_minute=1335))
    if append_2028_day:
        mins = np.array([1, 61, 931, 1380], dtype=np.int64)
        frames.append(pd.DataFrame({
            "time": pd.to_datetime(_bar_stamps_ct("2028-01-03", mins)),
            "open": 20010.0, "high": 20015.0, "low": 20005.0, "close": 20010.0, "volume": 50.0,
        }))
    return pd.concat(frames, ignore_index=True), fwd_dates


def _make_trade(
    *,
    slot: str = "VORB",
    signal_bar: str = "09:00",
    status: str = "MATCHED",
    settlement: str | None = "CONFIRMED",
    bot: str = "FastFunded50K",
    build: str = "v9",
    entry_ticks: float | None = 1.0,
    exit_ticks: float | None = 0.5,
    total_ticks: float | None = None,
    flags: list[str] | None = None,
    path_div: bool = False,
    include_settlement: bool = True,
) -> dict:
    tr = {
        "slot": slot,
        "signalBar": signal_bar,
        "status": status,
        "bot": bot,
        "build": build,
        "flags": list(flags or []),
        "pathDivergence": path_div,
        "entryVsNextOpenTicks": entry_ticks,
        "exitVsExpectedTicks": exit_ticks,
    }
    if total_ticks is not None:
        tr["totalSlipTicks"] = total_ticks
    if include_settlement:
        tr["settlement"] = settlement
    return tr


def _make_drift_doc(
    *,
    scope_through: str,
    last_complete_session: str,
    bars_through: str,
    sessions: list[dict],
    scope_from: str | None = None,
    include_scope_from: bool = True,
    problem: str | None = None,
    unread_logs: list[str] | None = None,
    incomplete_trades: list[dict] | None = None,
    generated_utc: str = "2027-07-15T22:00:00Z",
) -> dict:
    scope = {"through": scope_through}
    if include_scope_from:
        scope["from"] = scope_from
    return {
        "schema": "telemetry.drift.v1",
        "generatedUtc": generated_utc,
        "scope": scope,
        "problem": problem,
        "bars": {
            "from": "2026-07-01T17:01",
            "through": bars_through,
            "last_complete_session": last_complete_session,
        },
        "unread_logs": list(unread_logs or []),
        "incomplete_trades": list(incomplete_trades or []),
        "sessions": sessions,
    }


def _make_qualified_sessions(
    fwd_dates: list[str],
    n_signals: int,
    *,
    siblings: int = 2,
    entry_ticks: float = 1.0,
    exit_ticks: float = 0.5,
) -> list[dict]:
    sessions: list[dict] = []
    n_days = len(fwd_dates)
    for i in range(n_signals):
        day = fwd_dates[i % n_days]
        cycle = i // n_days
        sig_bar = f"{9 + (cycle // 4):02d}:{(cycle % 4) * 15:02d}"
        for a in range(siblings):
            sessions.append({
                "tradingDate": day,
                "alias": f"lucid_f{a + 1}",
                "firm": "lucid",
                "bot": "FastFunded50K",
                "build": "v9",
                "idle": False,
                "twin_audited": True,
                "flags": [],
                "trades": [
                    _make_trade(
                        slot="VORB" if i % 2 == 0 else "VBreak2",
                        signal_bar=sig_bar,
                        entry_ticks=entry_ticks,
                        exit_ticks=exit_ticks,
                        total_ticks=entry_ticks + exit_ticks,
                    )
                ],
            })
    return sessions


def _flock_worker(state_root_str: str, study_id: str, through: str, out_q) -> None:
    try:
        res = shadow_forward.evaluate_study(study_id=study_id, through=through, state_root=Path(state_root_str))
        out_q.put(("ok", res["status"], res["seq"], res["entry_hash"]))
    except Exception as exc:
        out_q.put(("err", repr(exc)))


class ShadowForwardTest(unittest.TestCase):
    def setUp(self):
        tmp_base = "/tmp" if Path("/tmp").is_dir() and os.access("/tmp", os.W_OK) else None
        self.tmp = tempfile.TemporaryDirectory(prefix="ats_shadow_fwd_test_", dir=tmp_base)
        self.addCleanup(self.tmp.cleanup)
        self.state_root = Path(self.tmp.name)
        (self.state_root / "bars").mkdir(parents=True, exist_ok=True)
        self.cal = instruments.load_calendar("cme_equity_index")

    def _write_bars(self, df: pd.DataFrame) -> Path:
        p = self.state_root / shadow_forward.BARS_RELPATH
        df.to_parquet(p, index=False)
        return p

    def _write_drift(self, doc: dict) -> Path:
        p = self.state_root / shadow_forward.DRIFT_RELPATH
        p.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
        return p

    def _run_cli(self, *args: str) -> subprocess.CompletedProcess:
        env = dict(os.environ)
        env["PYTHONPATH"] = str(SRC_DIR)
        return subprocess.run(
            [sys.executable, "-B", "-m", "harness.shadow_forward", *args],
            cwd=str(HARNESS_ROOT),
            env=env,
            capture_output=True,
            text=True,
        )

    def _register_study13(self, study_id: str, start_date: str = START_DATE) -> dict:
        buf = io.StringIO()
        with patch.object(shadow_forward, "_utc_now", return_value=PRE_OPEN_UTC), contextlib.redirect_stdout(buf):
            rc = shadow_forward.main([
                "register",
                "--study-id", study_id,
                "--start-date", start_date,
                "--reservation-file", str(STUDY13_RES),
                "--arm", "p1_1500_m1500",
                "--state-root", str(self.state_root),
            ])
        self.assertEqual(rc, 0)
        return shadow_forward.verify_study(study_id=study_id, state_root=self.state_root)

    def test_calendar_2027_capacity_and_holidays(self):
        self.assertEqual(self.cal.last_date, "2027-12-31")
        for hol in ("2026-12-25", "2027-01-01", "2027-03-26", "2027-12-24"):
            self.assertIn(hol, self.cal.full_holidays)
        self.assertEqual(self.cal.early_closes["2026-12-24"], 1155)
        self.assertEqual(self.cal.early_closes["2027-11-25"], 1140)
        self.assertEqual(self.cal.early_closes["2027-11-26"], 1155)
        self.assertEqual(self.cal.session_end("2027-12-31"), 1380)
        eligible = shadow_forward._eligible_calendar_sessions(self.cal, "2027-01-04")
        self.assertEqual(len(eligible), 258)
        self.assertEqual(eligible[-252], "2027-01-12")
        self.assertEqual(len(shadow_forward._eligible_calendar_sessions(self.cal, "2027-01-13")), 251)

    def test_study13_end_to_end(self):
        """Integrated proof: register via main() with mocked clock, evaluate/verify/status via real CLI subprocesses."""
        sid = "study13_e2e"
        self._register_study13(sid, START_DATE)

        # Verify production CLI rejects --now-utc outright.
        bad_cli = self._run_cli(
            "register", "--study-id", "bad_now", "--start-date", START_DATE,
            "--reservation-file", str(STUDY13_RES), "--arm", "p1_1500_m1500",
            "--state-root", str(self.state_root), "--now-utc", "2027-01-01T00:00:00Z",
        )
        self.assertNotEqual(bad_cli.returncode, 0)

        # Day-1 15:15 CT (m=1335) partial regular session must be excluded -> PENDING_START without appending.
        df_partial_d1, _ = _build_fixture_bars(self.cal, forward_count=0, append_partial_1515=True)
        self._write_bars(df_partial_d1)
        self._write_drift(_make_drift_doc(
            scope_through=START_DATE, last_complete_session="2026-12-31",
            bars_through=f"{START_DATE}T15:15", sessions=[],
        ))
        res_pend = self._run_cli("evaluate", "--study-id", sid, "--state-root", str(self.state_root), "--json")
        self.assertEqual(res_pend.returncode, 0, res_pend.stderr)
        pend_doc = json.loads(res_pend.stdout)
        self.assertEqual(pend_doc["status"], "PENDING_START")
        self.assertFalse(pend_doc["appended"])

        # Verify Day-1 eval fees ($780.50 vs $156.10 base; $1,115.00 vs $223.00 list_223) on 1 completed forward day.
        df_d1, fwd_d1 = _build_fixture_bars(self.cal, forward_count=1)
        self._write_bars(df_d1)
        self._write_drift(_make_drift_doc(
            scope_through=fwd_d1[-1], last_complete_session=fwd_d1[-1],
            bars_through=f"{fwd_d1[-1]}T16:00", sessions=[],
        ))
        res_d1 = self._run_cli("evaluate", "--study-id", sid, "--state-root", str(self.state_root), "--json")
        self.assertEqual(res_d1.returncode, 0, res_d1.stderr)
        d1_doc = json.loads(res_d1.stdout)
        self.assertEqual(d1_doc["status"], "RUNNING")
        self.assertAlmostEqual(d1_doc["scenarios"]["base"]["candidate"]["total_eval_fees"], 780.50, places=2)
        self.assertAlmostEqual(d1_doc["scenarios"]["base"]["incumbent"]["total_eval_fees"], 156.10, places=2)
        self.assertAlmostEqual(d1_doc["scenarios"]["list_223"]["candidate"]["total_eval_fees"], 1115.00, places=2)
        self.assertAlmostEqual(d1_doc["scenarios"]["list_223"]["incumbent"]["total_eval_fees"], 223.00, places=2)

        # Stage 1: 130 finalized forward sessions + 4 provisional tail bars (NO --through flag).
        # Place qualified signals on forward days [1..35] so Day 1's accepted empty drift prefix stays immutable.
        df_130, fwd_130 = _build_fixture_bars(self.cal, forward_count=130, append_tail_bars=4)
        self._write_bars(df_130)
        as_of_130 = fwd_130[-1]
        end_130 = shadow_forward._expected_bar_end_ct(as_of_130, self.cal.session_end(as_of_130)).strftime("%Y-%m-%dT%H:%M")
        stage1_sessions = _make_qualified_sessions(fwd_130[1:], 35, siblings=2, entry_ticks=1.0, exit_ticks=0.5)
        self._write_drift(_make_drift_doc(
            scope_through=as_of_130,
            last_complete_session=as_of_130,
            bars_through=end_130,
            sessions=stage1_sessions,
        ))
        res_130 = self._run_cli("evaluate", "--study-id", sid, "--state-root", str(self.state_root), "--json")
        self.assertEqual(res_130.returncode, 0, res_130.stderr)
        doc_130 = json.loads(res_130.stdout)
        self.assertEqual(doc_130["status"], "RUNNING")
        self.assertEqual(doc_130["as_of_date"], as_of_130)
        self.assertEqual(doc_130["n_forward_sessions"], 130)
        self.assertEqual(doc_130["forward_signals_verified"], 35)
        self.assertEqual(doc_130["trading_mode"], "unknown_from_masked_audit")
        self.assertIsNotNone(doc_130["interim_126_report"])
        self.assertEqual(doc_130["interim_126_report"]["sessions"], 126)
        self.assertIsNotNone(doc_130["diagnostic_measured_replay"])
        self.assertFalse(doc_130["diagnostic_measured_replay"]["decision_bearing"])

        # Bit-for-bit parity against direct fleet_sim.simulate_fleet_path across all 5 frozen scenarios.
        direct_grid, _ = shadow_forward._load_bounded_bars(self.state_root / shadow_forward.BARS_RELPATH, self.cal)
        keep_idx = [i for i, d in enumerate(direct_grid.dates) if d <= as_of_130]
        direct_grid = shadow_forward._slice_grid(direct_grid, keep_idx)
        A = signals.compute_yardstick(direct_grid)
        eo, E = signals.build_events(direct_grid, include_s6=False, suppress_shortened_vb2=True)
        fwd_idx = np.array([i for i, d in enumerate(direct_grid.dates) if d >= START_DATE], dtype=np.int64)
        inc_pol = lucid_bridge.lucid_phase1_policy()
        res_payload = json.loads(STUDY13_RES.read_text(encoding="utf-8"))
        cand_pol = lucid_bridge.resolve_arm_policies(
            {"candidate": {}}, arm_policies={"candidate": res_payload["arm_policies"]["p1_1500_m1500"]}
        )[0]["candidate"]
        self.assertTrue(inc_pol.dual_book_payout_check)
        self.assertTrue(cand_pol.dual_book_payout_check)
        for sc_name, cfg in shadow_forward.SCENARIO_SPECS:
            fr = studies.Friction(cfg["rt_fee"], cfg["slip_ticks"], cfg["slip_ticks"])
            e_t, t_t, s_t = studies._leg_slip_arrays(fr)
            zeros = np.zeros((len(direct_grid.dates), 4), dtype=np.float64)
            paths = fleet_sim.precompute_funded_paths(
                direct_grid.O, direct_grid.H, direct_grid.L, direct_grid.C, direct_grid.session_end,
                A, eo, E, e_t, t_t, s_t, zeros, False,
            )
            evals = fleet_sim.precompute_eval_outcomes(
                direct_grid.O, direct_grid.H, direct_grid.L, direct_grid.C, direct_grid.session_end,
                A, eo, E, e_t, t_t, s_t, zeros, False, cfg["rt_fee"],
            )
            c_res = fleet_sim.simulate_fleet_path(
                fwd_idx, A, eo, E, paths, evals,
                studies.staff(inc_pol, "lucid", fr)._replace(lucid_eval_fee=cfg["eval_fee"], real_rt_fee=cfg["rt_fee"]),
            )
            k_res = fleet_sim.simulate_fleet_path(
                fwd_idx, A, eo, E, paths, evals,
                studies.staff(cand_pol, "lucid", fr)._replace(lucid_eval_fee=cfg["eval_fee"], real_rt_fee=cfg["rt_fee"]),
            )
            self.assertEqual(doc_130["scenarios"][sc_name]["incumbent"]["net_after_tax_cash"], float(c_res.net_after_tax_cash))
            self.assertEqual(doc_130["scenarios"][sc_name]["candidate"]["net_after_tax_cash"], float(k_res.net_after_tax_cash))

        # Day 131 partial 15:15 CT (m=1335) snapshot + regenerated generatedUtc stays idempotent unchanged RUNNING.
        df_130_p1515, _ = _build_fixture_bars(self.cal, forward_count=130, append_partial_1515=True)
        self._write_bars(df_130_p1515)
        self._write_drift(_make_drift_doc(
            scope_through="2027-07-14",
            last_complete_session=as_of_130,
            bars_through="2027-07-14T15:15",
            sessions=stage1_sessions,
            generated_utc="2027-07-14T20:16:00Z",
        ))
        res_idem = self._run_cli("evaluate", "--study-id", sid, "--state-root", str(self.state_root), "--json")
        self.assertEqual(res_idem.returncode, 0, res_idem.stderr)
        idem_doc = json.loads(res_idem.stdout)
        self.assertFalse(idem_doc["appended"])
        self.assertEqual(idem_doc["entry_hash"], doc_130["entry_hash"])

        # Verified status --json must report all 6 required fields accurately at Stage 1.
        st_130 = self._run_cli("status", "--study-id", sid, "--state-root", str(self.state_root), "--json")
        self.assertEqual(st_130.returncode, 0, st_130.stderr)
        st_doc = json.loads(st_130.stdout)
        self.assertEqual(st_doc["status"], "RUNNING")
        self.assertEqual(st_doc["as_of_date"], as_of_130)
        self.assertEqual(st_doc["n_forward_sessions"], 130)
        self.assertEqual(st_doc["forward_signals_verified"], 35)
        self.assertEqual(st_doc["last_accepted_as_of_date"], as_of_130)
        self.assertEqual(st_doc["entry_hash"], doc_130["entry_hash"])

        # Stage 2: extend to 252 finalized forward sessions spanning both 2027 DST transitions & holidays -> PASSED.
        df_252, fwd_252 = _build_fixture_bars(self.cal, forward_count=252)
        self._write_bars(df_252)
        as_of_252 = fwd_252[-1]
        end_252 = shadow_forward._expected_bar_end_ct(as_of_252, self.cal.session_end(as_of_252)).strftime("%Y-%m-%dT%H:%M")
        self._write_drift(_make_drift_doc(
            scope_through=as_of_252,
            last_complete_session=as_of_252,
            bars_through=end_252,
            sessions=stage1_sessions,
        ))
        res_252 = self._run_cli("evaluate", "--study-id", sid, "--state-root", str(self.state_root), "--json")
        self.assertEqual(res_252.returncode, 0, res_252.stderr)
        doc_252 = json.loads(res_252.stdout)
        self.assertEqual(doc_252["status"], "PASSED")
        self.assertEqual(doc_252["n_forward_sessions"], 252)
        self.assertEqual(doc_252["as_of_date"], as_of_252)
        self.assertGreater(
            doc_252["scenarios"]["base"]["candidate"]["net_after_tax_cash"],
            doc_252["scenarios"]["base"]["incumbent"]["net_after_tax_cash"],
        )

        ver_cli = self._run_cli("verify", "--study-id", sid, "--state-root", str(self.state_root), "--json")
        st_cli = self._run_cli("status", "--study-id", sid, "--state-root", str(self.state_root), "--json")
        self.assertEqual(ver_cli.returncode, 0, ver_cli.stderr)
        self.assertEqual(st_cli.returncode, 0, st_cli.stderr)
        ver_doc = json.loads(ver_cli.stdout)
        st2_doc = json.loads(st_cli.stdout)
        self.assertEqual(ver_doc["entry_hash"], doc_252["entry_hash"])
        self.assertEqual(st2_doc["entry_hash"], doc_252["entry_hash"])
        self.assertEqual(st2_doc["last_accepted_as_of_date"], as_of_252)
        self.assertEqual(st2_doc["status"], "PASSED")

        # Refuses advancing a terminal ledger.
        with self.assertRaises(ValueError):
            shadow_forward.evaluate_study(study_id=sid, state_root=self.state_root)

    def test_dual_book_payout_boundary_500_vs_0(self):
        """Confirm lucid_phase1_policy() enforces dual_book_payout_check ($0 vs bare FleetPolicy $500)."""
        days = 2
        O = np.full((days, 1381), np.nan)
        H = np.full((days, 1381), np.nan)
        L = np.full((days, 1381), np.nan)
        C = np.full((days, 1381), np.nan)
        for d in range(days):
            for m in (944, 945, 946, 1365, 1380):
                O[d, m] = H[d, m] = L[d, m] = C[d, m] = 10000.0
        E = np.array([[0, 944, 2, 1, 200, 1000, 1365]], dtype=np.float64)
        eo = np.array([0, 1, 1], dtype=np.int64)
        P = np.array([[50.0, 946.0, 50.5, 2.0, 10000.0, 10050.5]], dtype=np.float64)
        start_state = fleet_sim._Account(cash=4200.0, floor=100.0, cycle_start=3000.0, best=400.0, paid=0, qualifying=0)
        bare = fleet_sim.FleetPolicy(reserves_5=lucid_bridge.UNMODIFIED_V9_RESERVES, real_rt_fee=1.0)
        inc = lucid_bridge.lucid_phase1_policy()
        _, _, amt_bare, _, _, _ = fleet_sim._funded_day(0, eo, E, P, start_state, bare)
        _, _, amt_inc, _, _, _ = fleet_sim._funded_day(0, eo, E, P, start_state, inc)
        self.assertAlmostEqual(amt_bare, 500.0)
        self.assertAlmostEqual(amt_inc, 0.0)

    def test_weak_edge_reaches_insufficient_evidence(self):
        sid = "study13_weak"
        self._register_study13(sid)
        df_252, fwd_252 = _build_fixture_bars(self.cal, forward_count=252, pattern="weak")
        self._write_bars(df_252)
        as_of = fwd_252[-1]
        end_ct = shadow_forward._expected_bar_end_ct(as_of, self.cal.session_end(as_of)).strftime("%Y-%m-%dT%H:%M")
        self._write_drift(_make_drift_doc(
            scope_through=as_of, last_complete_session=as_of, bars_through=end_ct,
            sessions=_make_qualified_sessions(fwd_252, 30, siblings=1),
        ))
        row = shadow_forward.evaluate_study(study_id=sid, state_root=self.state_root)
        self.assertEqual(row["status"], "INSUFFICIENT_EVIDENCE")

    def test_shortened_session_confirmation(self):
        """Shortened session (2027-01-18 MLK Day, m=1140) requires subsequent bar session or drift confirmation."""
        sid = "short_confirm"
        self._register_study13(sid)
        eligible = shadow_forward._eligible_calendar_sessions(self.cal, START_DATE)
        mlk_idx = eligible.index("2027-01-18") + 1
        df, fwd = _build_fixture_bars(self.cal, forward_count=mlk_idx)
        self._write_bars(df)
        prev_day = fwd[-2]
        self._write_drift(_make_drift_doc(
            scope_through=prev_day, last_complete_session=prev_day,
            bars_through=f"{prev_day}T16:00", sessions=[],
        ))
        r1 = shadow_forward.evaluate_study(study_id=sid, state_root=self.state_root)
        self.assertEqual(r1["as_of_date"], prev_day)
        # Confirm via drift last_complete_session == 2027-01-18, and separately via subsequent bar session (d+1).
        self._write_drift(_make_drift_doc(
            scope_through="2027-01-18", last_complete_session="2027-01-18",
            bars_through="2027-01-18T12:00", sessions=[],
        ))
        r2 = shadow_forward.evaluate_study(study_id=sid, state_root=self.state_root)
        self.assertEqual(r2["as_of_date"], "2027-01-18")
        self.assertEqual(r2["status"], "RUNNING")

        sid_bar = "short_confirm_by_next_bar"
        self._register_study13(sid_bar)
        df_next, fwd_next = _build_fixture_bars(self.cal, forward_count=mlk_idx + 1)
        self._write_bars(df_next)
        # Even with --through 2027-01-18 and stale drift last_complete_session, d+1 bar in file confirms 2027-01-18 finalized.
        self._write_drift(_make_drift_doc(
            scope_through="2027-01-18", last_complete_session=prev_day,
            bars_through="2027-01-18T12:00", sessions=[],
        ))
        r_bar = shadow_forward.evaluate_study(study_id=sid_bar, through="2027-01-18", state_root=self.state_root)
        self.assertEqual(r_bar["as_of_date"], "2027-01-18")
        self.assertEqual(r_bar["status"], "HOLD")
        self.assertIn("DRIFT_BARS_STALE", r_bar["hold_reasons"])

    def test_hold_and_clean_same_date_recovery_including_2028_rollover(self):
        """Stale T15:15 audit, PENDING_LIVE_LOG (no settlement), UNSETTLED, unaudited, PAUSE_LIMIT, ACT, gap, & 2028 rollover."""
        sid = "hold_recover"
        self._register_study13(sid)
        df, fwd = _build_fixture_bars(self.cal, forward_count=10)
        self._write_bars(df)
        d_asof = fwd[-1]
        _, _, ledger_path, head_path = shadow_forward._ledger_paths(self.state_root, sid)

        # 1) Producer-formatted T15:15 vs finalized T16:00 regular session -> HOLD (replaces .head.json, preserves last_accepted=None).
        self._write_drift(_make_drift_doc(
            scope_through=d_asof, last_complete_session=d_asof,
            bars_through=f"{d_asof}T15:15",
            sessions=_make_qualified_sessions(fwd, 30, siblings=1),
        ))
        r_stale = shadow_forward.evaluate_study(study_id=sid, state_root=self.state_root)
        self.assertEqual(r_stale["status"], "HOLD")
        self.assertIn("DRIFT_BARS_THROUGH_STALE", r_stale["hold_reasons"])
        self.assertIsNone(r_stale["last_accepted_as_of_date"])
        head = json.loads(head_path.read_text(encoding="utf-8"))
        self.assertEqual(head["entry_hash"], r_stale["entry_hash"])
        self.assertEqual(head["status"], "HOLD")

        # 2) Audited PENDING_LIVE_LOG row WITHOUT a settlement field alongside 30 qualified signals -> HOLD.
        sessions_pending = _make_qualified_sessions(fwd, 30, siblings=1)
        sessions_pending.append({
            "tradingDate": d_asof, "alias": "lucid_f3", "firm": "lucid", "bot": "FastFunded50K", "build": "v9",
            "idle": False, "twin_audited": True, "flags": [],
            "trades": [_make_trade(status="PENDING_LIVE_LOG", include_settlement=False, entry_ticks=None, exit_ticks=None)],
        })
        self._write_drift(_make_drift_doc(
            scope_through=d_asof, last_complete_session=d_asof, bars_through=f"{d_asof}T16:00",
            sessions=sessions_pending,
        ))
        r_plog = shadow_forward.evaluate_study(study_id=sid, state_root=self.state_root)
        self.assertEqual(r_plog["status"], "HOLD")
        self.assertIn("DRIFT_PENDING_TRADE_STATUS", r_plog["hold_reasons"])
        self.assertEqual(r_plog["forward_signals_verified"], 30)

        # 3) PENDING status, UNSETTLED, UNPROVEN settlement, & pathDivergence -> HOLD.
        for tag, tr_patch, expected_reason in (
            ("pending_status", {"status": "PENDING"}, "DRIFT_PENDING_TRADE_STATUS"),
            ("unsettled", {"settlement": "UNSETTLED"}, "DRIFT_UNSETTLED_TRADE"),
            ("unproven", {"settlement": "UNPROVEN"}, "DRIFT_UNSETTLED_TRADE"),
            ("path_div", {"pathDivergence": True}, "DRIFT_PATH_DIVERGENCE"),
        ):
            sessions_case = _make_qualified_sessions(fwd, 30, siblings=1)
            sessions_case[0]["trades"][0].update(tr_patch)
            self._write_drift(_make_drift_doc(
                scope_through=d_asof, last_complete_session=d_asof, bars_through=f"{d_asof}T16:00",
                sessions=sessions_case,
            ))
            r_case = shadow_forward.evaluate_study(study_id=sid, state_root=self.state_root)
            self.assertEqual(r_case["status"], "HOLD", tag)
            self.assertIn(expected_reason, r_case["hold_reasons"], tag)

        # 4) twin_audited=False -> HOLD.
        sessions_unau = _make_qualified_sessions(fwd, 30, siblings=1)
        sessions_unau[0]["twin_audited"] = False
        self._write_drift(_make_drift_doc(
            scope_through=d_asof, last_complete_session=d_asof, bars_through=f"{d_asof}T16:00",
            sessions=sessions_unau,
        ))
        r_unau = shadow_forward.evaluate_study(study_id=sid, state_root=self.state_root)
        self.assertEqual(r_unau["status"], "HOLD")
        self.assertIn("DRIFT_SESSION_UNAUDITED", r_unau["hold_reasons"])

        # 5) PAUSE_LIMIT (30 complete fills > 10.0 ticks, <= 15.0) and SLIPPAGE_REGIME_ACT (>= 3 fills > p99).
        self._write_drift(_make_drift_doc(
            scope_through=d_asof, last_complete_session=d_asof, bars_through=f"{d_asof}T16:00",
            sessions=_make_qualified_sessions(fwd, 6, siblings=5, entry_ticks=6.0, exit_ticks=6.0),
        ))
        r_pause = shadow_forward.evaluate_study(study_id=sid, state_root=self.state_root)
        self.assertEqual(r_pause["status"], "HOLD")
        self.assertIn("PAUSE_LIMIT", r_pause["hold_reasons"])

        self._write_drift(_make_drift_doc(
            scope_through=d_asof, last_complete_session=d_asof, bars_through=f"{d_asof}T16:00",
            sessions=_make_qualified_sessions(fwd, 3, siblings=1, entry_ticks=25.0, exit_ticks=25.0),
        ))
        r_act = shadow_forward.evaluate_study(study_id=sid, state_root=self.state_root)
        self.assertEqual(r_act["status"], "HOLD")
        self.assertIn("SLIPPAGE_REGIME_ACT", r_act["hold_reasons"])

        # 6) Clean same-date recovery when drift clears.
        accepted_10_sessions = _make_qualified_sessions(fwd, 30, siblings=1, entry_ticks=1.0, exit_ticks=0.5)
        self._write_drift(_make_drift_doc(
            scope_through=d_asof, last_complete_session=d_asof, bars_through=f"{d_asof}T16:00",
            sessions=accepted_10_sessions,
        ))
        r_ok = shadow_forward.evaluate_study(study_id=sid, state_root=self.state_root)
        self.assertEqual(r_ok["status"], "RUNNING")
        self.assertEqual(r_ok["last_accepted_as_of_date"], d_asof)

        # 7) Interior session gap -> HOLD, then clean recovery.
        df_gap, _ = _build_fixture_bars(self.cal, forward_count=12, drop_forward_idx=10)
        self._write_bars(df_gap)
        eligible = shadow_forward._eligible_calendar_sessions(self.cal, START_DATE)
        d12 = eligible[11]
        self._write_drift(_make_drift_doc(
            scope_through=d12, last_complete_session=d12, bars_through=f"{d12}T16:00",
            sessions=accepted_10_sessions,
        ))
        r_gap = shadow_forward.evaluate_study(study_id=sid, state_root=self.state_root)
        self.assertEqual(r_gap["status"], "HOLD")
        self.assertIn("INTERIOR_SESSION_GAP", r_gap["hold_reasons"])
        self.assertEqual(r_gap["last_accepted_as_of_date"], d_asof)

        # 8) Delayed final-session recovery after January 2028 bars appear in bars file.
        df_2028, fwd_252 = _build_fixture_bars(self.cal, forward_count=252, append_2028_day=True)
        self._write_bars(df_2028)
        d252 = fwd_252[-1]
        self._write_drift(_make_drift_doc(
            scope_through="2028-01-03", last_complete_session="2028-01-03", bars_through="2028-01-03T16:00",
            sessions=accepted_10_sessions,
        ))
        r_final = shadow_forward.evaluate_study(study_id=sid, state_root=self.state_root)
        self.assertEqual(r_final["status"], "PASSED")
        self.assertEqual(r_final["as_of_date"], d252)
        self.assertEqual(r_final["n_forward_sessions"], 252)
        self.assertTrue(ledger_path.is_file())

    def test_incomplete_measurement_exclusion_29_plus_1(self):
        """29 complete signals + 1 matched row with exitVsExpectedTicks=None -> verified=29, excluded from operational denominator, HOLD at 252."""
        sid = "incomplete_29"
        self._register_study13(sid)
        df_252, fwd_252 = _build_fixture_bars(self.cal, forward_count=252)
        self._write_bars(df_252)
        d252 = fwd_252[-1]
        end_252 = shadow_forward._expected_bar_end_ct(d252, self.cal.session_end(d252)).strftime("%Y-%m-%dT%H:%M")
        sessions = _make_qualified_sessions(fwd_252, 29, siblings=1, entry_ticks=1.0, exit_ticks=0.5)
        sessions.append({
            "tradingDate": fwd_252[29], "alias": "lucid_f1", "firm": "lucid", "bot": "FastFunded50K", "build": "v9",
            "idle": False, "twin_audited": True, "flags": [],
            "trades": [_make_trade(entry_ticks=20.0, exit_ticks=None, total_ticks=None)],
        })
        self._write_drift(_make_drift_doc(
            scope_through=d252, last_complete_session=d252, bars_through=end_252, sessions=sessions,
        ))
        row = shadow_forward.evaluate_study(study_id=sid, state_root=self.state_root)
        self.assertEqual(row["forward_signals_verified"], 29)
        self.assertEqual(row["drift_summary"]["complete_rt_fills"], 29)
        self.assertEqual(row["status"], "HOLD")
        self.assertIn("INSUFFICIENT_QUALIFIED_SIGNALS", row["hold_reasons"])

    def test_producer_exact_split_fill_rounding_47_000000_vs_47_000001(self):
        """47.000000 serialized totalSlipTicks -> WATCH; 47.000001 rounded-leg sum -> ACT."""
        base_sessions = []
        for i in range(3):
            base_sessions.append({
                "tradingDate": f"2027-01-0{4 + i}", "alias": "lucid_f1", "firm": "lucid",
                "bot": "FastFunded50K", "build": "v9", "idle": False, "twin_audited": True, "flags": [],
                "trades": [_make_trade(entry_ticks=23.5000004, exit_ticks=23.5000004, total_ticks=47.0)],
            })
        doc_watch = _make_drift_doc(
            scope_through="2027-01-06", last_complete_session="2027-01-06",
            bars_through="2027-01-06T16:00", sessions=base_sessions,
        )
        s_watch = tbbo.summarize_qualified_forward_drift(
            doc_watch, firm="lucid", start_date="2027-01-04", end_date="2027-01-06",
            expected_bar_end_ct="2027-01-06T16:00",
        )
        self.assertEqual(s_watch["mean_fill_total_ticks"], 47.0)
        self.assertEqual(s_watch["overall_slip_regime"], "WATCH")
        self.assertEqual(s_watch["hold_reasons"], [])

        act_sessions = json.loads(json.dumps(base_sessions))
        for sess in act_sessions:
            sess["trades"][0].pop("totalSlipTicks", None)
        doc_act = _make_drift_doc(
            scope_through="2027-01-06", last_complete_session="2027-01-06",
            bars_through="2027-01-06T16:00", sessions=act_sessions,
        )
        s_act = tbbo.summarize_qualified_forward_drift(
            doc_act, firm="lucid", start_date="2027-01-04", end_date="2027-01-06",
            expected_bar_end_ct="2027-01-06T16:00",
        )
        self.assertEqual(s_act["mean_fill_total_ticks"], 47.000001)
        self.assertEqual(s_act["overall_slip_regime"], "ACT")
        self.assertIn("SLIPPAGE_REGIME_ACT", s_act["hold_reasons"])

    def test_failed_vetoes_parity_stop_limit_outlay_and_ruin(self):
        # 1) Parity mismatch variants -> FAILED.
        for idx, (label, sess_flags, tr_kwargs) in enumerate([
            ("yardstick", ["YARDSTICK_MISMATCH"], {}),
            ("stop_mismatch", [], {"flags": ["STOP_MISMATCH"]}),
            ("missed_unexplained", [], {"status": "MISSED_UNEXPLAINED"}),
            ("phantom", [], {"status": "PHANTOM_SIGNAL"}),
        ]):
            sid = f"fail_parity_{idx}"
            self._register_study13(sid)
            df, fwd = _build_fixture_bars(self.cal, forward_count=2)
            self._write_bars(df)
            self._write_drift(_make_drift_doc(
                scope_through=fwd[-1], last_complete_session=fwd[-1], bars_through=f"{fwd[-1]}T16:00",
                sessions=[{
                    "tradingDate": fwd[0], "alias": "lucid_f1", "firm": "lucid",
                    "bot": "FastFunded50K", "build": "v9", "idle": False, "twin_audited": True,
                    "flags": sess_flags, "trades": [_make_trade(**tr_kwargs)],
                }],
            ))
            r = shadow_forward.evaluate_study(study_id=sid, state_root=self.state_root)
            self.assertEqual(r["status"], "FAILED", label)
            self.assertIn("PARITY_MISMATCH", r["fail_reasons"])
            # verify/status must exit 1 on FAILED ledger.
            cli_st = self._run_cli("status", "--study-id", sid, "--state-root", str(self.state_root), "--json")
            self.assertEqual(cli_st.returncode, 1)

        # 2) Fill-level STOP_LIMIT (30 complete fills across 6 five-account signals > 15 ticks) -> FAILED (not PAUSE).
        sid_stop = "fail_stop_limit"
        self._register_study13(sid_stop)
        df, fwd = _build_fixture_bars(self.cal, forward_count=6)
        self._write_bars(df)
        self._write_drift(_make_drift_doc(
            scope_through=fwd[-1], last_complete_session=fwd[-1], bars_through=f"{fwd[-1]}T16:00",
            sessions=_make_qualified_sessions(fwd, 6, siblings=5, entry_ticks=8.0, exit_ticks=8.0),
        ))
        r_stop = shadow_forward.evaluate_study(study_id=sid_stop, state_root=self.state_root)
        self.assertEqual(r_stop["status"], "FAILED")
        self.assertIn("STOP_LIMIT", r_stop["fail_reasons"])
        self.assertNotIn("PAUSE_LIMIT", r_stop["hold_reasons"])

        # 3) Outlay breach (> $2,500 standard & > $5,000 list) & ruin under continuous losing days -> FAILED.
        sid_lose = "fail_outlay_ruin"
        with patch.object(shadow_forward, "_utc_now", return_value=PRE_OPEN_UTC):
            shadow_forward.register_study(
                study_id=sid_lose, start_date=START_DATE,
                candidate_policy_json=json.dumps({
                    "canary_gate": False, "stagger": 0, "rebuy_cooldown": 0,
                    "freeze_after_fails": 100, "freeze_sessions": 0, "stop_after_fails": 100,
                }),
                state_root=self.state_root,
            )
        df_l, fwd_l = _build_fixture_bars(self.cal, forward_count=20, pattern="losing")
        self._write_bars(df_l)
        self._write_drift(_make_drift_doc(
            scope_through=fwd_l[-1], last_complete_session=fwd_l[-1], bars_through=f"{fwd_l[-1]}T16:00",
            sessions=[],
        ))
        r_lose = shadow_forward.evaluate_study(study_id=sid_lose, state_root=self.state_root)
        self.assertEqual(r_lose["status"], "FAILED")
        self.assertIn("OUTLAY_CAP_BREACH:base", r_lose["fail_reasons"])
        self.assertIn("CANDIDATE_RUIN:list_223", r_lose["fail_reasons"])

        # 4) Stress-only ruin: base survives with 0 ruin & outlay <= $2,500, while list_223 ruins -> FAILED.
        sid_stress_ruin = "fail_stress_only_ruin"
        with patch.object(shadow_forward, "_utc_now", return_value=PRE_OPEN_UTC):
            shadow_forward.register_study(
                study_id=sid_stress_ruin, start_date=START_DATE,
                candidate_policy_json=json.dumps({
                    "canary_gate": False, "stagger": 0, "rebuy_cooldown": 0,
                    "freeze_after_fails": 100, "freeze_sessions": 0, "stop_after_fails": 100,
                }),
                state_root=self.state_root,
            )
        # Mock scenario outputs cleanly to prove stress-only ruin veto without depending on specific bar noise.
        df_s2, fwd_s2 = _build_fixture_bars(self.cal, forward_count=2)
        self._write_bars(df_s2)
        self._write_drift(_make_drift_doc(
            scope_through=fwd_s2[-1], last_complete_session=fwd_s2[-1], bars_through=f"{fwd_s2[-1]}T16:00",
            sessions=[],
        ))
        real_eval_scenarios = shadow_forward._evaluate_scenarios_snapshot

        def _stress_only_ruin(*args, **kwargs):
            snap = real_eval_scenarios(*args, **kwargs)
            snap["track2_4tick"]["candidate"]["ruined"] = 1.0
            return snap

        with patch.object(shadow_forward, "_evaluate_scenarios_snapshot", side_effect=_stress_only_ruin):
            r_sr = shadow_forward.evaluate_study(study_id=sid_stress_ruin, state_root=self.state_root)
        self.assertEqual(r_sr["status"], "FAILED")
        self.assertEqual(r_sr["scenarios"]["base"]["candidate"]["ruined"], 0.0)
        self.assertIn("CANDIDATE_RUIN:track2_4tick", r_sr["fail_reasons"])

    def test_historical_prefix_tamper_and_backward_through_refusal(self):
        sid = "prefix_monotonic"
        self._register_study13(sid)
        df_5, fwd_5 = _build_fixture_bars(self.cal, forward_count=5)
        self._write_bars(df_5)
        self._write_drift(_make_drift_doc(
            scope_through=fwd_5[-1], last_complete_session=fwd_5[-1], bars_through=f"{fwd_5[-1]}T16:00",
            sessions=_make_qualified_sessions(fwd_5, 5, siblings=1),
        ))
        r_acc = shadow_forward.evaluate_study(study_id=sid, state_root=self.state_root)
        self.assertEqual(r_acc["status"], "RUNNING")
        self.assertEqual(r_acc["last_accepted_as_of_date"], fwd_5[-1])

        _, _, ledger_path, head_path = shadow_forward._ledger_paths(self.state_root, sid)
        ledger_before = ledger_path.read_bytes()
        head_before = head_path.read_bytes()

        # Backward --through inside accepted window AND strictly before start_date -> nonzero exit, untouched ledger+head.
        for bad_through in (fwd_5[2], "2026-12-31"):
            proc = self._run_cli(
                "evaluate", "--study-id", sid, "--through", bad_through, "--state-root", str(self.state_root)
            )
            self.assertNotEqual(proc.returncode, 0, bad_through)
            self.assertEqual(ledger_path.read_bytes(), ledger_before)
            self.assertEqual(head_path.read_bytes(), head_before)

        # Mutate previously finalized Day 2 bars on same-date re-evaluation -> HOLD HISTORICAL_PREFIX_CHANGED.
        df_mut_same, _ = _build_fixture_bars(self.cal, forward_count=5, mutate_forward_idx=1)
        self._write_bars(df_mut_same)
        r_mut1 = shadow_forward.evaluate_study(study_id=sid, state_root=self.state_root)
        self.assertEqual(r_mut1["status"], "HOLD")
        self.assertIn("HISTORICAL_PREFIX_CHANGED", r_mut1["hold_reasons"])
        self.assertEqual(r_mut1["last_accepted_as_of_date"], fwd_5[-1])

        # Mutate previously finalized Day 2 bars on later-date evaluation -> HOLD HISTORICAL_PREFIX_CHANGED.
        df_mut_later, fwd_7 = _build_fixture_bars(self.cal, forward_count=7, mutate_forward_idx=1)
        self._write_bars(df_mut_later)
        self._write_drift(_make_drift_doc(
            scope_through=fwd_7[-1], last_complete_session=fwd_7[-1], bars_through=f"{fwd_7[-1]}T16:00",
            sessions=_make_qualified_sessions(fwd_7, 7, siblings=1),
        ))
        r_mut2 = shadow_forward.evaluate_study(study_id=sid, state_root=self.state_root)
        self.assertEqual(r_mut2["status"], "HOLD")
        self.assertIn("HISTORICAL_PREFIX_CHANGED", r_mut2["hold_reasons"])
        self.assertEqual(r_mut2["last_accepted_as_of_date"], fwd_5[-1])

    def test_refusals_clock_capacity_dirty_ticks_warmup_scope_paths_and_truncation(self):
        # 1) Post-17:00 CT registration refused.
        with patch.object(shadow_forward, "_utc_now", return_value=datetime(2027, 1, 3, 23, 0, 0, tzinfo=timezone.utc)):
            with self.assertRaises(ValueError):
                shadow_forward.register_study(
                    study_id="late_reg", start_date=START_DATE,
                    reservation_file=STUDY13_RES, arm="p1_1500_m1500", state_root=self.state_root,
                )

        # 2) Insufficient remaining calendar sessions (2027-01-13 has 251 < 252).
        with patch.object(shadow_forward, "_utc_now", return_value=datetime(2027, 1, 12, 22, 0, 0, tzinfo=timezone.utc)):
            with self.assertRaises(ValueError):
                shadow_forward.register_study(
                    study_id="short_cal", start_date="2027-01-13",
                    reservation_file=STUDY13_RES, arm="p1_1500_m1500", state_root=self.state_root,
                )

        # 3) Candidate identical to unmodified incumbent refused.
        with patch.object(shadow_forward, "_utc_now", return_value=PRE_OPEN_UTC):
            with self.assertRaises(ValueError):
                shadow_forward.register_study(
                    study_id="noop_cand", start_date=START_DATE,
                    candidate_policy_json=json.dumps({"min_request": 500.0}),
                    state_root=self.state_root,
                )

        # 4) Dirty code_version (+uncommitted) refused.
        with patch.object(shadow_forward, "_utc_now", return_value=PRE_OPEN_UTC), \
             patch.object(studies, "code_version", return_value="abc123+uncommitted"):
            with self.assertRaises(ValueError):
                shadow_forward.register_study(
                    study_id="dirty_code", start_date=START_DATE,
                    reservation_file=STUDY13_RES, arm="p1_1500_m1500", state_root=self.state_root,
                )

        # 5) Uncommitted --reservation-file refused.
        fake_ok = subprocess.CompletedProcess([], 0, stdout="", stderr="")
        fake_dirty = subprocess.CompletedProcess([], 0, stdout=" M research-harness/packs/x/reservation.json\n", stderr="")
        with patch.object(shadow_forward, "_utc_now", return_value=PRE_OPEN_UTC), \
             patch.object(studies, "code_version", return_value="deadbeef"), \
             patch.object(shadow_forward.subprocess, "run", side_effect=[fake_ok, fake_dirty]):
            with self.assertRaises(ValueError):
                shadow_forward.register_study(
                    study_id="dirty_res", start_date=START_DATE,
                    reservation_file=STUDY13_RES, arm="p1_1500_m1500", state_root=self.state_root,
                )

        # 6) Research-path state_root, holdout-date path, and symlink escape refused.
        with patch.object(shadow_forward, "_utc_now", return_value=PRE_OPEN_UTC):
            with self.assertRaises(ValueError):
                shadow_forward.register_study(
                    study_id="bad_root", start_date=START_DATE,
                    reservation_file=STUDY13_RES, arm="p1_1500_m1500", state_root=HARNESS_ROOT / "tmp_bad",
                )
            with self.assertRaises(ValueError):
                shadow_forward.register_study(
                    study_id="bad_holdout_path", start_date=START_DATE,
                    reservation_file=STUDY13_RES, arm="p1_1500_m1500",
                    state_root=self.state_root / "2026-08-01_holdout",
                )
        sid = "neg_evals"
        self._register_study13(sid)

        tmp_base = "/tmp" if Path("/tmp").is_dir() and os.access("/tmp", os.W_OK) else None
        outside_dir = tempfile.TemporaryDirectory(prefix="ats_shadow_escape_", dir=tmp_base)
        self.addCleanup(outside_dir.cleanup)
        outside_file = Path(outside_dir.name) / "outside.parquet"
        outside_file.write_bytes(b"")
        bars_link = self.state_root / shadow_forward.BARS_RELPATH
        if bars_link.exists() or bars_link.is_symlink():
            bars_link.unlink()
        bars_link.symlink_to(outside_file)
        with self.assertRaises(ValueError):
            shadow_forward.evaluate_study(study_id=sid, state_root=self.state_root)
        bars_link.unlink()

        # 7) Off-tick back-adjusted bars refused.
        df_bad, fwd_2 = _build_fixture_bars(self.cal, forward_count=2)
        df_bad.loc[df_bad.index[-1], "close"] = 20010.10
        self._write_bars(df_bad)
        self._write_drift(_make_drift_doc(
            scope_through=fwd_2[-1], last_complete_session=fwd_2[-1], bars_through=f"{fwd_2[-1]}T16:00", sessions=[],
        ))
        with self.assertRaises(ValueError):
            shadow_forward.evaluate_study(study_id=sid, state_root=self.state_root)

        # 8) < 120 qualifying VORB warm-up sessions refused.
        df_short_wu, fwd_2 = _build_fixture_bars(self.cal, warmup_count=50, forward_count=2)
        self._write_bars(df_short_wu)
        with self.assertRaises(ValueError):
            shadow_forward.evaluate_study(study_id=sid, state_root=self.state_root)

        # 9) Missing scope["from"] or non-null scope["from"] refused.
        df_ok, fwd_2 = _build_fixture_bars(self.cal, forward_count=2)
        self._write_bars(df_ok)
        self._write_drift(_make_drift_doc(
            scope_through=fwd_2[-1], last_complete_session=fwd_2[-1], bars_through=f"{fwd_2[-1]}T16:00",
            sessions=[], include_scope_from=False,
        ))
        with self.assertRaises(ValueError):
            shadow_forward.evaluate_study(study_id=sid, state_root=self.state_root)

        self._write_drift(_make_drift_doc(
            scope_through=fwd_2[-1], last_complete_session=fwd_2[-1], bars_through=f"{fwd_2[-1]}T16:00",
            sessions=[], scope_from="2027-01-01",
        ))
        with self.assertRaises(ValueError):
            shadow_forward.evaluate_study(study_id=sid, state_root=self.state_root)

        # 10) Valid evaluation followed by tail truncation detection via .head.json.
        self._write_drift(_make_drift_doc(
            scope_through=fwd_2[-1], last_complete_session=fwd_2[-1], bars_through=f"{fwd_2[-1]}T16:00",
            sessions=[],
        ))
        shadow_forward.evaluate_study(study_id=sid, state_root=self.state_root)
        _, _, ledger_path, _ = shadow_forward._ledger_paths(self.state_root, sid)
        lines = ledger_path.read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(lines), 2)
        ledger_path.write_text(lines[0] + "\n", encoding="utf-8")
        with self.assertRaises(ValueError):
            shadow_forward.verify_study(study_id=sid, state_root=self.state_root)

    def test_flock_serialization_concurrent_evaluators(self):
        sid = "concurrent_lock"
        self._register_study13(sid)
        df_4, fwd_4 = _build_fixture_bars(self.cal, forward_count=4)
        self._write_bars(df_4)
        self._write_drift(_make_drift_doc(
            scope_through=fwd_4[-1], last_complete_session=fwd_4[-1], bars_through=f"{fwd_4[-1]}T16:00",
            sessions=[],
        ))
        ctx = multiprocessing.get_context("spawn")
        q = ctx.Queue()
        procs = [
            ctx.Process(target=_flock_worker, args=(str(self.state_root), sid, fwd_4[-1], q))
            for _ in range(3)
        ]
        for p in procs:
            p.start()
        for p in procs:
            p.join(timeout=60)
            self.assertEqual(p.exitcode, 0)
        results = [q.get(timeout=5) for _ in procs]
        self.assertTrue(all(r[0] == "ok" and r[1] == "RUNNING" for r in results), results)
        verified = shadow_forward.verify_study(study_id=sid, state_root=self.state_root)
        self.assertEqual(verified["rows"], 2)  # Genesis + 1 idempotent RUNNING row


if __name__ == "__main__":
    unittest.main()
