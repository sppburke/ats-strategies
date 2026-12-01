"""Daily net ledgers of the worked-order replay of one run, at one schedule length, for a ladder of sizes.

python3 ats_ledger.py <run_id> [--T 3] [--sizes 1 2 3 ...] [--output ats/ledger_<run_id>_T3.json]

The replay of this folder is used unchanged (worked_data.prepare, worked_replay.replay, worked_metrics.Evaluation),
with the cost model's main scenario ("sel") over the whole run, as `worked.py <run_id> --holdout-fraction 1` runs it.
The settlement reserve is extended the way worked.frontier extends it. What this adds is the daily ledger of every
size, which the frontier files do not keep, so that several positions can be added up day by day."""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np

import worked  # noqa: F401  (sets the import path and the numba cache the replay expects)
import multi  # noqa: E402  (a row of q contracts of the classes with their own order size counts as q rows of one, as in the cost figures; 2026-12-01)
multi.install()
from worked_data import prepare
from worked_metrics import Evaluation
from worked_replay import replay

HERE = Path(__file__).resolve().parent
LADDER = (1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 25, 30, 40, 50, 75, 100)
SCENARIO = "sel"


def ledgers(run_id, T=3, sizes=LADDER, scenario=SCENARIO):
    sizes = sorted({int(n) for n in sizes})
    data = prepare(run_id, scenario, max_horizon=max(T, 1), max_size=max(256, sizes[-1]))
    reserve = 0
    while True:
        ev = Evaluation(data, holdout_fraction=1, extra_settlement_sessions=reserve)
        last, res = ev.scoring_end - 1, {}
        for n in sizes:
            res[n] = replay(data, n, T)
            last = max(last, int(res[n]["last_day"]))
        if last >= ev.scoring_end and last + 1 - data["window_days"] > reserve:
            reserve = last + 1 - data["window_days"]
            continue
        break
    end = max(ev.scoring_end, last + 1)
    cal = data["cal"]
    if end > len(cal):
        raise ValueError(f"{run_id}: the ledger runs past the calendar ({end} > {len(cal)})")
    rows, daily = {}, {}
    for n in sizes:
        r = ev.row(res[n], n)
        net = ev._scored(res[n]["daily_net"], end)
        ex = r["executed_exit_orders"]
        if not np.isfinite(net).all():
            # a child order fell in a minute the model cannot price: the size has no daily result
            rows[n] = {"n": n, "priced": False, "unpriced_days": int((~np.isfinite(net)).sum()), "unresolved": r["full_unresolved"],
                       "missing_child_features": r["missing_child_features"], "executed_exit_orders": ex,
                       "late_exits": r["full_deadline_misses"]}
            continue
        rows[n] = {"n": n, "priced": True, "net_usd_day": float(net.mean()), "sd_usd_day": float(net.std(ddof=1)),
                   "sharpe": float(net.mean() / net.std(ddof=1) * math.sqrt(252)) if net.std(ddof=1) > 0 else None,
                   "executed_exit_orders": ex, "late_exits": r["full_deadline_misses"], "late_by_type": r["late_by_type"],
                   "late_share": (r["full_deadline_misses"] / ex if ex else None),
                   "trades_priced": r["trades"], "contracts_entered": r["entered"],
                   "entered_share": (r["entered"] / (n * r["trades"]) if r["trades"] else None),
                   "unresolved": r["full_unresolved"],
                   "row_net_usd_day": r["full_supported_net_usd_day"], "row_sd_usd_day": r["full_supported_sd_usd_day"]}
        daily[n] = [round(float(x), 2) for x in net]
    m = ev.metadata
    return {"run_id": run_id, "scenario": scenario, "T": T, "sizes": sizes, "root": data["root"],
            "sample": {k: m[k] for k in ("first_session", "last_session", "sessions", "settlement_sessions", "raw_trades", "excluded_trades")}
            | {"excluded_first": (m["excluded_dates"] or [None])[0], "excluded_last": (m["excluded_dates"] or [None])[-1],
               "excluded_sessions": len(m["excluded_dates"])},
            "dates": [cal[i].date().isoformat() for i in range(end)], "rows": rows, "daily": daily}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("run_id")
    p.add_argument("--T", type=int, default=3)
    p.add_argument("--sizes", type=int, nargs="+", default=LADDER)
    p.add_argument("--output", type=Path)
    a = p.parse_args()
    out = a.output or HERE / "ats" / f"ledger_{a.run_id}_T{a.T}.json"
    o = ledgers(a.run_id, a.T, a.sizes)
    tmp = out.with_suffix(".tmp")
    tmp.write_text(json.dumps(o, separators=(",", ":"), allow_nan=False) + "\n")
    tmp.replace(out)
    print(f"{a.run_id} T={a.T}: " + " | ".join(
        f"N{n}: ${r['net_usd_day']:,.0f} Sh {r['sharpe']:.2f} late {r['late_share']:.1%} in {r['entered_share']:.1%}"
        for n, r in o["rows"].items() if n in (1, 5, 10, 20, 50) and r["priced"])
          + " | not priced: " + (", ".join(str(n) for n, r in o["rows"].items() if not r["priced"]) or "none"))


if __name__ == "__main__":
    main()
