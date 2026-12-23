#!/usr/bin/env python3
"""Gate A bit-exact C# <-> Python parity + Gate C cross-feed signal diagnostic.

Run inside the kernel sandbox:
    scripts/sandbox.sh --mode=build -- env PYTHONPATH=src python3 -B scripts/verify_gate_a.py
"""
from __future__ import annotations

import bisect
import concurrent.futures
import csv
import json
import os
import subprocess
from datetime import date, datetime, timedelta
from pathlib import Path

import numpy as np

from harness.data import BarGrid, MNQ_PACK, STATE_ROOT, load_nt_backadj, load_unadj_dev, write_bars_bin
from harness.gate_b_verify import compare_payout_csvs, compare_trade_csvs
from harness.signals import build_events, compute_yardstick
from harness.sim_core import run_eval_chain, run_funded_chain

WS = Path(__file__).resolve().parents[1]
VENDOR = STATE_ROOT / "vendor" if (STATE_ROOT / "vendor").exists() else WS / "vendor"
DRIVER_CS = MNQ_PACK / "csharp" / "Driver.cs" if (MNQ_PACK / "csharp" / "Driver.cs").exists() else WS / "csharp" / "Driver.cs"
BUILD = STATE_ROOT / ".build" / "gate_a"
CSHARP_DIR = STATE_ROOT / ".build" / "csharp"
REFS = VENDOR / "refs"
REPORTS = MNQ_PACK / "reports" if (MNQ_PACK / "reports").exists() else WS / "reports"

NT_EXCEPTIONS = ("2020-09-10", "2020-09-11", "2020-10-23", "2025-08-29")
CHAIN_START = "2019-11-25"
EPOCH_DATE = date(1970, 1, 1)


def _bar_ts(days: np.ndarray, d_idx: int, m: int) -> str:
    d = EPOCH_DATE + timedelta(days=int(days[d_idx]))
    dt = datetime(d.year, d.month, d.day) - timedelta(hours=7) + timedelta(minutes=int(m))
    return dt.strftime("%Y-%m-%d %H:%M:%S")


def _write_py_trades(path: Path, grid: BarGrid, trades: np.ndarray) -> None:
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow([
            "entry_time", "exit_time", "side", "n", "entry", "exit",
            "type", "account", "x_after", "why", "stop_ticks", "target_ticks",
            "floor", "yardstick",
        ])
        for row in trades:
            ed, em, xd, xm = int(row[0]), int(row[1]), int(row[2]), int(row[3])
            w.writerow([
                _bar_ts(grid.days, ed, em),
                _bar_ts(grid.days, xd, xm),
                int(row[4]),
                int(row[5]),
                f"{row[6]:.2f}",
                f"{row[7]:.2f}",
                int(row[8]),
                int(row[9]),
                f"{row[10]:.2f}",
                int(row[11]),
                int(row[12]),
                int(row[13]),
                f"{row[14]:.2f}",
                f"{row[15]:.4f}",
            ])


def _write_py_payouts(path: Path, grid: BarGrid, payouts: np.ndarray) -> None:
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["date", "account", "amount", "balance_after"])
        for row in payouts:
            d_idx = int(row[0])
            w.writerow([grid.dates[d_idx], int(row[1]), f"{row[2]:.2f}", f"{row[3]:.2f}"])


def _run_driver(target: str, bars_bin: Path, out_csv: Path, extra_args: list[str]) -> tuple[int, str, str]:
    dotnet = Path(os.environ.get("DOTNET_ROOT", Path.home() / ".dotnet-sdk")) / "dotnet"
    cmd = [str(dotnet), str(CSHARP_DIR / f"Driver_{target}.dll"), str(bars_bin), str(out_csv), *extra_args]
    res = subprocess.run(cmd, capture_output=True, text=True)
    return res.returncode, res.stdout.strip(), res.stderr.strip()


def _payout_path(trades_csv: Path) -> Path:
    return trades_csv.with_name(trades_csv.stem + "_payouts.csv")


def _exc_mask(grid: BarGrid, dates: tuple[str, ...]) -> np.ndarray:
    s = set(dates)
    return np.array([d in s for d in grid.dates], dtype=np.bool_)


def _assert_pass(label: str, res: dict) -> dict:
    if not res.get("passed", False):
        raise RuntimeError(f"GATE A FAIL [{label}]: {json.dumps(res, indent=2)}")
    print(f"PASS [{label}]: rows={res.get('nt8_rows', res.get('driver_rows'))} diffs={res.get('diffs_count', 0)}")
    return res


def _gate_c_cross_feed(grid_nt_res: BarGrid, grid_unadj: BarGrid) -> dict:
    """Compare signals and 2026 Jan-May SPD-031 open-gap behavior across nt_backadj vs unadj_dev."""
    eo_nt, e_nt = build_events(grid_nt_res, include_s6=False, suppress_shortened_vb2=True)
    eo_un, e_un = build_events(grid_unadj, include_s6=False, suppress_shortened_vb2=True)

    d0_nt = bisect.bisect_left(grid_nt_res.dates, CHAIN_START)
    d0_un = bisect.bisect_left(grid_unadj.dates, CHAIN_START)
    common_dates = sorted(set(grid_nt_res.dates[d0_nt:]) & set(grid_unadj.dates[d0_un:]))
    nt_idx = {d: i for i, d in enumerate(grid_nt_res.dates)}
    un_idx = {d: i for i, d in enumerate(grid_unadj.dates)}

    def sig_set(grid, eo, E, dates, typ):
        idx = {d: i for i, d in enumerate(grid.dates)}
        out = {}
        for d in dates:
            di = idx[d]
            rows = E[eo[di]:eo[di + 1]]
            hits = [(int(r[1]), int(r[3])) for r in rows if int(r[2]) == typ]
            if hits:
                out[d] = hits
        return out

    vorb_nt = sig_set(grid_nt_res, eo_nt, e_nt, common_dates, 2)
    vorb_un = sig_set(grid_unadj, eo_un, e_un, common_dates, 2)
    vb2_nt = sig_set(grid_nt_res, eo_nt, e_nt, common_dates, 3)
    vb2_un = sig_set(grid_unadj, eo_un, e_un, common_dates, 3)

    vorb_both = sum(1 for d in common_dates if d in vorb_nt and d in vorb_un)
    vorb_exact = sum(1 for d in common_dates if d in vorb_nt and vorb_nt[d] == vorb_un.get(d))
    vb2_both = sum(1 for d in common_dates if d in vb2_nt and d in vb2_un)
    vb2_exact = sum(1 for d in common_dates if d in vb2_nt and vb2_nt[d] == vb2_un.get(d))

    # Jan-May 2026 SPD-031 diagnostic (per-contract median-aligned open-gap & Feb 2 shift check)
    jm_dates = [d for d in common_dates if "2026-01-01" <= d <= "2026-05-31"]
    h6_diffs, m6_diffs, vorb_jm_diffs = [], [], []
    for d in jm_dates:
        i_nt, i_un = nt_idx[d], un_idx[d]
        o_nt, o_un = grid_nt_res.O[i_nt, 931], grid_unadj.O[i_un, 931]
        if np.isfinite(o_nt) and np.isfinite(o_un):
            diff = float(o_nt - o_un)
            if d < "2026-03-16":
                h6_diffs.append(diff)
            elif d > "2026-03-18":
                m6_diffs.append(diff)
        if vorb_nt.get(d) != vorb_un.get(d):
            vorb_jm_diffs.append({
                "date": d,
                "nt_backadj": vorb_nt.get(d),
                "unadj_dev": vorb_un.get(d),
            })

    def _contract_summary(diffs):
        if not diffs:
            return {"sessions": 0, "median_offset_pts": 0.0, "aligned_disagree_gt_1tick": 0}
        med = float(np.median(diffs))
        return {
            "sessions": len(diffs),
            "median_offset_pts": round(med, 4),
            "aligned_disagree_gt_1tick": sum(1 for x in diffs if abs(x - med) > 0.25),
        }

    h6_s, m6_s = _contract_summary(h6_diffs), _contract_summary(m6_diffs)
    return {
        "window": f"{common_dates[0]}..{common_dates[-1]}",
        "common_sessions": len(common_dates),
        "nt_only_sessions": sorted(set(grid_nt_res.dates[d0_nt:]) - set(grid_unadj.dates[d0_un:])),
        "unadj_only_sessions": sorted(set(grid_unadj.dates[d0_un:]) - set(grid_nt_res.dates[d0_nt:])),
        "vorb": {
            "nt_days": len(vorb_nt),
            "unadj_days": len(vorb_un),
            "both_days": vorb_both,
            "exact_minute_side_match": vorb_exact,
        },
        "vbreak2": {
            "nt_days": len(vb2_nt),
            "unadj_days": len(vb2_un),
            "both_days": vb2_both,
            "exact_minute_side_match": vb2_exact,
        },
        "jan_may_2026_spd031": {
            "mnqh6": h6_s,
            "mnqm6": m6_s,
            "total_aligned_disagreements_gt_1tick": h6_s["aligned_disagree_gt_1tick"] + m6_s["aligned_disagree_gt_1tick"],
            "vorb_diff_count": len(vorb_jm_diffs),
            "vorb_diffs_sample": vorb_jm_diffs[:10],
        },
    }


def main() -> int:
    BUILD.mkdir(parents=True, exist_ok=True)
    REPORTS.mkdir(parents=True, exist_ok=True)

    # 1. Compile all 4 C# drivers only if missing or stale (still verifies vendor/ MANIFEST every run)
    if subprocess.run(["sha256sum", "-c", "--quiet", "MANIFEST.sha256"], cwd=VENDOR).returncode != 0:
        raise RuntimeError("vendor/ MANIFEST.sha256 check failed")
    driver_src_mtime = max(
        p.stat().st_mtime
        for p in [DRIVER_CS, *VENDOR.glob("*.cs")]
    )
    need_compile = any(
        not (CSHARP_DIR / f"Driver_{t}.dll").exists()
        or (CSHARP_DIR / f"Driver_{t}.dll").stat().st_mtime < driver_src_mtime
        for t in ("V3", "V5", "V48", "V9")
    )
    if need_compile:
        rc = subprocess.run(["bash", str(WS / "scripts" / "run_csharp_parity.sh"), "--compile-only"]).returncode
        if rc != 0:
            raise RuntimeError("C# compile-only failed")

    # 2. Load datasets and build bars.bin
    grid_nt = load_nt_backadj("parity")
    grid_un = load_unadj_dev(drop_anomalies=True)
    bars_nt = BUILD / "bars_nt_backadj.bin"
    bars_un = BUILD / "bars_unadj_dev.bin"
    n_nt = write_bars_bin(grid_nt, bars_nt, max_date="2026-12-08")
    n_un = write_bars_bin(grid_un, bars_un, max_date="2026-07-31")
    print(f"bars.bin built: nt_backadj={n_nt:,} bars ({len(grid_nt.dates)} days), unadj_dev={n_un:,} bars ({len(grid_un.dates)} days)", flush=True)

    # 3. Launch all 7 C# Driver replays concurrently (bounded to 3 workers inside CPUQuota=400%)
    cs_v3 = BUILD / "cs_v3_nt.csv"
    cs_v5 = BUILD / "cs_v5_nt.csv"
    cs_v5_neg = BUILD / "cs_v5_neg.csv"
    cs_v48_nt = BUILD / "cs_v48_nt_backadj.csv"
    cs_v9_nt = BUILD / "cs_v9_nt_backadj.csv"
    cs_v48_un = BUILD / "cs_v48_unadj_dev.csv"
    cs_v9_un = BUILD / "cs_v9_unadj_dev.csv"

    jobs = {
        "v3": ("V3", bars_nt, cs_v3, ["--end", "2026-12-08"]),
        "v5": ("V5", bars_nt, cs_v5, ["--end", "2026-12-08", "--exceptions", ",".join(NT_EXCEPTIONS)]),
        "v5_neg": ("V5", bars_nt, cs_v5_neg, ["--end", "2026-12-08", "--expect-fail"]),
        "v48_nt": ("V48", bars_nt, cs_v48_nt, ["--end", "2026-12-08", "--profit-target", "3025", "--abandon", "300", "--enable-night", "0", "--cost", "2", "--max-micros", "40"]),
        "v9_nt": ("V9", bars_nt, cs_v9_nt, ["--end", "2026-12-08", "--exceptions", ",".join(NT_EXCEPTIONS), "--cost", "2", "--max-micros", "40"]),
        "v48_un": ("V48", bars_un, cs_v48_un, ["--end", "2026-07-31", "--profit-target", "3025", "--abandon", "300", "--enable-night", "0", "--cost", "2", "--max-micros", "40"]),
        "v9_un": ("V9", bars_un, cs_v9_un, ["--end", "2026-07-31", "--cost", "2", "--max-micros", "40"]),
    }
    cs_results: dict[str, tuple[int, str, str]] = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        futs = {k: pool.submit(_run_driver, *v) for k, v in jobs.items()}
        for k, fut in futs.items():
            rc, out, err = fut.result()
            if rc != 0:
                raise RuntimeError(f"Driver job {k} failed (rc={rc}): {out}\n{err}")
            cs_results[k] = (rc, out, err)
            print(f"Driver[{k}]: {out}", flush=True)

    d0_nt = bisect.bisect_left(grid_nt.dates, CHAIN_START)
    d1_nt = len(grid_nt.dates)
    d0_un = bisect.bisect_left(grid_un.dates, CHAIN_START)
    d1_un = len(grid_un.dates)
    A_nt = compute_yardstick(grid_nt)
    A_un = compute_yardstick(grid_un)
    exc_nt = _exc_mask(grid_nt, NT_EXCEPTIONS)
    exc_none_nt = np.zeros(len(grid_nt.dates), dtype=np.bool_)
    exc_none_un = np.zeros(len(grid_un.dates), dtype=np.bool_)

    receipt: dict = {"gate_a": {}, "gate_c": {}}

    # --- CHECK 1: V3 (legacy eval) C# == nt_chain_2.csv == Python ---
    receipt["gate_a"]["v3_cs_vs_ref"] = _assert_pass(
        "V3 C# vs vendor/refs/nt_chain_2.csv",
        compare_trade_csvs(REFS / "nt_chain_2.csv", cs_v3, is_funded=False),
    )

    eo_nt_leg, e_nt_leg = build_events(grid_nt, include_s6=True, suppress_shortened_vb2=False)
    tr_v3, pass_v3, acc_v3 = run_eval_chain(
        grid_nt.O, grid_nt.H, grid_nt.L, grid_nt.C, grid_nt.session_end, A_nt,
        eo_nt_leg, e_nt_leg, d0_nt, d1_nt,
        3000.0, 2000.0, 100.0, 1000.0, 60.0, 30, 40, 2.0,
        0.20, 0.30, 0.20, 1350, True, False,
    )
    py_v3 = BUILD / "py_v3_nt.csv"
    _write_py_trades(py_v3, grid_nt, tr_v3)
    receipt["gate_a"]["v3_py_vs_cs"] = _assert_pass(
        "V3 Python vs C#",
        compare_trade_csvs(cs_v3, py_v3, is_funded=False),
    )
    receipt["gate_a"]["v3_summary"] = {"trades": int(len(tr_v3)), "passes": int(pass_v3), "accounts": int(acc_v3)}

    # --- CHECK 2: V5 (legacy funded) C# == funded_chain_v11.csv + funded_payouts_v11.csv == Python ---
    receipt["gate_a"]["v5_cs_trades_vs_ref"] = _assert_pass(
        "V5 C# trades vs vendor/refs/funded_chain_v11.csv",
        compare_trade_csvs(REFS / "funded_chain_v11.csv", cs_v5, is_funded=True),
    )
    v5_pay_ref = _assert_pass(
        "V5 C# payouts vs vendor/refs/funded_payouts_v11.csv",
        compare_payout_csvs(REFS / "funded_payouts_v11.csv", _payout_path(cs_v5), compare_markers=False),
    )
    if v5_pay_ref.get("driver_markers_count") != 4:
        raise RuntimeError(f"Expected 4 exception markers in V5 payouts, got {v5_pay_ref.get('driver_markers_count')}")
    receipt["gate_a"]["v5_cs_payouts_vs_ref"] = v5_pay_ref

    eo_nt_leg_f, e_nt_leg_f = build_events(grid_nt, include_s6=False, suppress_shortened_vb2=False)
    tr_v5, pay_v5, acc_v5 = run_funded_chain(
        grid_nt.O, grid_nt.H, grid_nt.L, grid_nt.C, grid_nt.session_end, A_nt,
        eo_nt_leg_f, e_nt_leg_f, d0_nt, d1_nt,
        2000.0, 100.0, 40, 2.0, 0.30, 0.20, 1350,
        0.075, 0.10, 1e9, 300.0, 2000.0, 400.0, 100.0, True, False, exc_nt,
    )
    py_v5 = BUILD / "py_v5_nt.csv"
    py_v5_pay = BUILD / "py_v5_nt_payouts.csv"
    _write_py_trades(py_v5, grid_nt, tr_v5)
    _write_py_payouts(py_v5_pay, grid_nt, pay_v5)
    receipt["gate_a"]["v5_py_trades_vs_cs"] = _assert_pass(
        "V5 Python trades vs C#",
        compare_trade_csvs(cs_v5, py_v5, is_funded=False),
    )
    receipt["gate_a"]["v5_py_payouts_vs_cs"] = _assert_pass(
        "V5 Python payouts vs C#",
        compare_payout_csvs(_payout_path(cs_v5), py_v5_pay, compare_markers=False),
    )
    receipt["gate_a"]["v5_summary"] = {
        "trades": int(len(tr_v5)),
        "payouts": int(len(pay_v5)),
        "payout_sum": float(pay_v5[:, 2].sum()) if len(pay_v5) else 0.0,
        "accounts": int(acc_v5),
    }

    # --- CHECK 3: Negative settlement failure test (C# and Python) ---
    py_neg_ok = False
    try:
        run_funded_chain(
            grid_nt.O, grid_nt.H, grid_nt.L, grid_nt.C, grid_nt.session_end, A_nt,
            eo_nt_leg_f, e_nt_leg_f, d0_nt, d1_nt,
            2000.0, 100.0, 40, 2.0, 0.30, 0.20, 1350,
            0.075, 0.10, 1e9, 300.0, 2000.0, 400.0, 100.0, True, False, exc_none_nt,
        )
    except ValueError as exc:
        py_neg_ok = "Incomplete funded session" in str(exc)
    if not py_neg_ok:
        raise RuntimeError("Python funded negative test did NOT raise Incomplete funded session!")
    print("PASS [Negative incomplete funded settlement]: C# and Python both refused settlement cleanly", flush=True)
    receipt["gate_a"]["negative_incomplete_settlement"] = {
        "passed": True,
        "funded_complete": False,
        "csharp_expect_fail_exit": cs_results["v5_neg"][0],
        "python_raised_incomplete": True,
    }

    # --- CHECK 4 & 5: Production V48 & V9 on BOTH nt_backadj AND unadj_dev ---
    datasets = [
        ("nt_backadj", grid_nt, A_nt, d0_nt, d1_nt, exc_nt, cs_v48_nt, cs_v9_nt),
        ("unadj_dev", grid_un, A_un, d0_un, d1_un, exc_none_un, cs_v48_un, cs_v9_un),
    ]
    for name, grid, A, d0, d1, emask, cs_v48, cs_v9 in datasets:
        eo_p, e_p = build_events(grid, include_s6=False, suppress_shortened_vb2=True)

        # V48
        tr_48, pass_48, acc_48 = run_eval_chain(
            grid.O, grid.H, grid.L, grid.C, grid.session_end, A,
            eo_p, e_p, d0, d1,
            3025.0, 2000.0, 100.0, 300.0, 60.0, 30, 40, 2.0,
            0.20, 0.30, 0.20, 1325, False, False,
        )
        py_v48 = BUILD / f"py_v48_{name}.csv"
        _write_py_trades(py_v48, grid, tr_48)
        receipt["gate_a"][f"v48_{name}_py_vs_cs"] = _assert_pass(
            f"V48 ({name}) Python vs C#",
            compare_trade_csvs(cs_v48, py_v48, is_funded=False),
        )
        receipt["gate_a"][f"v48_{name}_summary"] = {
            "trades": int(len(tr_48)), "passes": int(pass_48), "accounts": int(acc_48),
        }

        # V9
        tr_9, pay_9, acc_9 = run_funded_chain(
            grid.O, grid.H, grid.L, grid.C, grid.session_end, A,
            eo_p, e_p, d0, d1,
            2000.0, 100.0, 40, 2.0, 0.30, 0.20, 1325,
            0.075, 0.10, 0.20, 300.0, 2000.0, 400.0, 100.0, True, False, emask,
        )
        py_v9 = BUILD / f"py_v9_{name}.csv"
        py_v9_pay = BUILD / f"py_v9_{name}_payouts.csv"
        _write_py_trades(py_v9, grid, tr_9)
        _write_py_payouts(py_v9_pay, grid, pay_9)
        receipt["gate_a"][f"v9_{name}_py_trades_vs_cs"] = _assert_pass(
            f"V9 ({name}) Python trades vs C#",
            compare_trade_csvs(cs_v9, py_v9, is_funded=False),
        )
        v9_pay_cmp = _assert_pass(
            f"V9 ({name}) Python payouts vs C#",
            compare_payout_csvs(_payout_path(cs_v9), py_v9_pay, compare_markers=False),
        )
        expected_markers = 4 if name == "nt_backadj" else 0
        if v9_pay_cmp.get("nt8_markers_count") != expected_markers:
            raise RuntimeError(f"Expected {expected_markers} exception markers in V9 ({name}), got {v9_pay_cmp.get('nt8_markers_count')}")
        receipt["gate_a"][f"v9_{name}_py_payouts_vs_cs"] = v9_pay_cmp
        receipt["gate_a"][f"v9_{name}_summary"] = {
            "trades": int(len(tr_9)),
            "payouts": int(len(pay_9)),
            "payout_sum": float(pay_9[:, 2].sum()) if len(pay_9) else 0.0,
            "accounts": int(acc_9),
        }

    # --- CHECK 6: Gate C Cross-Feed Signal Divergence ---
    grid_nt_res = load_nt_backadj("research")
    receipt["gate_c"] = _gate_c_cross_feed(grid_nt_res, grid_un)
    receipt["status"] = "PASS"

    out_json = REPORTS / "gate_a_c_receipt.json"
    out_json.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(f"\nALL GATE A + GATE C CHECKS PASSED! Receipt written to {out_json.relative_to(WS)}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
