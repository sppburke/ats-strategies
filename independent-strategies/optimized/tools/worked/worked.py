"""Work one instrument's historical orders across minutes. See REPORT.md for conventions."""
from __future__ import annotations

import argparse
import json
import math
import os
from pathlib import Path
import sys

# Imported upstream modules reside in a read-only source tree.
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "lib"))
os.environ.setdefault("NUMBA_CACHE_DIR", str(HERE / ".cache" / "numba"))
import numpy as np
import capacity
from worked_data import prepare
from worked_metrics import Evaluation
from worked_replay import replay

HORIZONS = (1, 2, 3, 5, 10, 15, 20, 30)
SIZES = (1, 2, 3, 5, 10, 20, 50, 100)
SCENARIOS = (*capacity.SCENARIOS, "base_adverse")


def positive_integers(values, name):
    values = tuple(values)
    if not values or any(isinstance(v, bool) or int(v) != v or v < 1 for v in values):
        raise ValueError(f"{name} must contain positive integers")
    return sorted({int(v) for v in values})


def frontier(run_id, scenario="base", horizons=HORIZONS, sizes=SIZES, *, max_size=None,
             holdout_fraction=.25, cap_scale=1., delay_scale=1., adverse=False, sensitivity=False,
             extra_settlement_sessions=0):
    """Return dense constrained optima plus diagnostics beyond the first failure.

    Each horizon searches from one to the first failed size or max_size (default
    at least 256). A boundary optimum is explicitly right-censored. 'base_adverse'
    uses the base cost parameters and adverse whole-minute prices. Other scenarios
    can use the same proxy via adverse=True.
    """
    if Path(run_id).name != run_id or run_id in ("", ".", ".."):
        raise ValueError("Expected a result directory name")
    sizes = positive_integers(sizes, "sizes")
    horizons = positive_integers(horizons, "horizons")
    max_size = max(256, sizes[-1]) if max_size is None else positive_integers([max_size], "max_size")[0]
    if max_size < sizes[-1]:
        raise ValueError("max_size must include every requested diagnostic size")
    if not (0 < holdout_fraction <= 1 and math.isfinite(cap_scale) and cap_scale > 0
            and math.isfinite(delay_scale) and delay_scale >= 0):
        raise ValueError("Invalid evaluation fraction or execution sensitivity")
    adverse = adverse or scenario == "base_adverse"
    basis = "base" if scenario == "base_adverse" else scenario
    if basis not in capacity.SCENARIOS:
        raise ValueError(f"Unknown scenario {scenario!r}")
    data = prepare(run_id, basis, max_horizon=max(max(horizons), 5 if sensitivity else 1),
                   max_size=max(max_size, 20 if sensitivity else 1))
    ev = Evaluation(data, holdout_fraction=holdout_fraction, extra_settlement_sessions=extra_settlement_sessions)
    last_day = ev.scoring_end - 1
    output = dict(scenario=scenario, adverse=adverse, cap_scale=cap_scale, delay_scale=delay_scale,
                  max_size=max_size, requested_sizes=sizes, sample=ev.metadata, horizons={})
    output["sample"].update(root=data["root"], period_minutes=data["period"],
                            unmatched_fills=data["unmatched_fills"],
                            missing_session_close_bars=data["missing_clock_bars"])
    if data["period"] is None:
        output["sample"]["coverage_reason"] = "Unsupported fill resolution for minute-bar timing"
    for horizon in horizons:
        rows, daily = {}, {}

        def evaluate(n):
            nonlocal last_day
            result = replay(data, n, horizon, cap_scale=cap_scale, delay_scale=delay_scale, adverse=adverse)
            last_day = max(last_day, result["last_day"])
            rows[n] = ev.row(result, n)
            daily[n] = result["daily_net"]

        for n in range(1, max_size + 1):
            evaluate(n)
            if not rows[n]["feasible"]:
                break
        for n in sizes:
            if n not in rows:
                evaluate(n)
        ordered = [rows[n] for n in sorted(rows)]
        output["horizons"][str(horizon)] = dict(levels=ev.levels(ordered, daily), rows=ordered)
    if sensitivity:
        # Fixed design/size for cross-run comparisons; no re-selection after perturbing inputs.
        probes = []
        for scale, delay, extreme in ((.5, 1., False), (1., 1., False), (2., 1., False),
                                      (1., 0., False), (1., 1., True)):
            for n in (1, 5, 20):
                result = replay(data, n, 5, cap_scale=scale, delay_scale=delay, adverse=extreme)
                last_day = max(last_day, result["last_day"])
                probes.append(dict(cap_scale=scale, delay_scale=delay, adverse=extreme, T=5,
                                   metrics=ev.row(result, n)))
        output["sensitivity"] = probes
    if last_day >= ev.scoring_end:
        reserve = last_day + 1 - data["window_days"]
        del ev, data
        return frontier(run_id, scenario, horizons, sizes, max_size=max_size, holdout_fraction=holdout_fraction,
                        cap_scale=cap_scale, delay_scale=delay_scale, adverse=adverse, sensitivity=sensitivity,
                        extra_settlement_sessions=reserve)
    return output


def clean_json(value):
    """Encode undefined floating-point results as JSON null (NaN in Python)."""
    if isinstance(value, dict):
        return {str(k): clean_json(v) for k, v in value.items()}
    if isinstance(value, (list, tuple, np.ndarray)):
        return [clean_json(v) for v in value]
    if isinstance(value, np.generic):
        return clean_json(value.item())
    if isinstance(value, float) and not math.isfinite(value):
        return None
    return value


def fmt(v):
    return f"{v:.4g}" if isinstance(v, (float, np.floating)) else str(v)


def print_table(result):
    sample = result["sample"]
    print(f"\n{result['scenario']} | {sample['heldout_first']} to {sample['accounting_last_session']} | "
          f"{sample['heldout_intended_trades']} intended trades, "
          f"{sample['heldout_excluded_trades']} held-out exclusions "
          f"({sample['excluded_trades']} over the full run)")
    if "coverage_reason" in sample:
        print(sample["coverage_reason"])
    columns = ("n", "net_usd_day", "sd_usd_day", "sharpe", "gross_sharpe", "retention", "D",
               "unexecuted_entry_share", "late_exit_share", "stop_minutes_mean", "stop_minutes_p95", "stop_execution_loss_ticks",
               "unsupported", "unresolved", "full_unresolved")
    for horizon, item in result["horizons"].items():
        rows = item["rows"]
        costs = list(rows[0]["cost_ticks"])
        print(f"\n{result['scenario']}  T={horizon} minutes")
        print("  ".join((*columns, *costs)))
        for row in rows:
            print("  ".join(fmt(v) for v in [*(row[k] for k in columns), *(row["cost_ticks"][k] for k in costs)]))
        levels = item["levels"]
        print("  ".join(f"{k}={fmt(levels[k])}" for k in (
            "n_profit", "max_feasible", "deployment", "strict_deployment", "aum_profit", "aum_feasible",
            "aum_deployment", "first_failure", "bound")))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("run_id")
    p.add_argument("--scenarios", nargs="+", choices=SCENARIOS, default=SCENARIOS)
    p.add_argument("--horizons", type=int, nargs="+", default=HORIZONS)
    p.add_argument("--sizes", type=int, nargs="+", default=SIZES)
    p.add_argument("--max-size", type=int)
    p.add_argument("--holdout-fraction", type=float, default=.25,
                   help="Score the last fraction of the run calendar (1 for the full run)")
    p.add_argument("--cap-scale", type=float, default=1.)
    p.add_argument("--delay-scale", type=float, default=1.)
    p.add_argument("--adverse", action="store_true", help="Stress whole-minute fills at adverse high/low")
    p.add_argument("--sensitivity", action="store_true", help="Include fixed T=5 base cap and delay probes")
    p.add_argument("--output", type=Path)
    args = p.parse_args()
    path = args.output or Path(f"frontier_{args.run_id}.json")
    if not path.resolve().is_relative_to(HERE):
        p.error("Output must be inside the current project")
    result = {"run_id": args.run_id, "scenarios": {}}
    reserve = 0
    # A late liquidation can extend the synchronized scoring calendar for every scenario.
    while True:
        for sc in dict.fromkeys(args.scenarios):
            prior = result["scenarios"].get(sc)
            if prior and prior["sample"]["settlement_sessions"] >= reserve:
                continue
            result["scenarios"][sc] = frontier(
                args.run_id, sc, args.horizons, args.sizes, max_size=args.max_size,
                holdout_fraction=args.holdout_fraction, cap_scale=args.cap_scale,
                delay_scale=args.delay_scale, adverse=args.adverse,
                sensitivity=args.sensitivity and sc == "base", extra_settlement_sessions=reserve)
        reserves = [s["sample"]["settlement_sessions"] for s in result["scenarios"].values()]
        if min(reserves) == max(reserves):
            break
        reserve = max(reserves)
    for curve in result["scenarios"].values():
        print_table(curve)
    tmp = path.with_suffix(f".{os.getpid()}.tmp")
    try:
        with tmp.open("w") as fh:
            json.dump(clean_json(result), fh, allow_nan=False, separators=(",", ":"))
            fh.write("\n")
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)
    print(f"\nWrote {path}")


if __name__ == "__main__":
    main()
