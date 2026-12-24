"""Synthetic power at s=1 and B=2000. Usage: power_analysis.py SHARE LEVELS DRIFT FIRST_SEED COUNT OUT.json

SHARE sets the natural reversion. DRIFT, in ticks per minute after each signal, is a positive control.

Each history covers all 831 sessions. KEEP outranks every gain, so an arm is out once a mandatory stress loses money
in either era. A cheap B=250 pass rules an arm out only when that loss exceeds four standard errors. Any arm left is
judged by the harness on the full B=2000 design.
"""
import json
import sys

import numpy as np

from harness import lucid_bridge as lucid, prop_bridge, registry, stats
from harness.instruments import load_instrument
from harness.signals import compute_yardstick
from harness.studies import FLEETS, one_micro_trades
from packs.phase3_r2_slot10_mgc_reversion_lucid import run_study, synthetic
from packs.phase3_r2_slot10_mgc_reversion_lucid.strategy import generate_events

STRESSES = ("track2_2x", "half_edge", "stress_fee", "track2_1x", "list_223")


def history(share, levels, seed, drift=0.0, screen_b=250):
    design, mgc = run_study.build_design(), load_instrument("MGC")
    grid = synthetic.mgc_grid(share=share, seed=seed, levels=levels)
    if drift:
        grid = synthetic.add_edge(grid, generate_events(grid, mgc, run_study.PARAM_GRID[run_study.GRID_LAYOUT[0][-1]]), drift)
    grids = {"primary": grid}
    dates, yard = np.asarray(grid.dates), compute_yardstick(grid)
    eras = {e: np.flatnonzero((np.arange(len(dates)) >= 20) & (dates >= a) & (dates <= b))
            for e, (a, b) in design["era_bounds"].items()}
    worlds, arms = design["cost_scenarios"], {}
    for arm, params in run_study.PARAM_GRID.items():
        tape = lucid.build_phase1_tape(grid, yard, generate_events(grid, mgc, params), mode="standalone")
        eo, E, flags, names = tape

        def cash(world, idx, B):
            sc = worlds[world]
            if world not in priced:
                priced[world] = lucid.price_phase1_tape(grid, yard, eo, E, flags, names, sc, max_micros=40,
                                                        warmup_end_date=grid.dates[20], instrument=mgc)[:2]
            policy = lucid.lucid_phase1_policy()._replace(**dict(FLEETS["lucid"], lucid_eval_fee=sc["eval_fee"],
                                                                 real_rt_fee=sc["rt_fee"]))
            years = idx[stats.era_bootstrap_paths(len(idx), 21, B=B, seed=design["seed"])]
            return lucid._simulate_fleet_matrix(years, yard, eo, E, *priced[world], policy)

        priced, row, alive = {}, {}, True
        for era, idx in eras.items():
            c, r = cash("base", idx, screen_b)
            P = priced["base"][0]
            k = one_micro_trades(E, P)
            k = k[np.isin(E[k, 0], idx)]
            net = r["mean"]
            row[era] = dict(trades_per_day=len(k) / len(idx), gross_ticks=float(np.rint(P[k, 2] / 0.1).mean()) if len(k) else 0.0,
                            stop=float(E[k, 4].mean()) if len(k) else 0.0, base=net, p_zero_payouts=r["p_zero_payouts"],
                            micros=float(np.floor(150 / E[k, 4]).mean()) if len(k) else 0.0)
            for world in STRESSES:
                c, r = cash(world, idx, screen_b)
                row[era][world] = r["mean"]
                per = c.mean(axis=1)
                if r["mean"] < -4 * per.std(ddof=1) / len(per) ** 0.5:
                    alive = False
                    if world != "track2_2x":
                        break
                    row[era]["track2_1x"] = cash("track2_1x", idx, screen_b)[1]["mean"]
                    break
        arms[arm] = dict(row, screened_out=not alive)
    verdict, reasons = stats.KEEP, {}
    if not all(a["screened_out"] for a in arms.values()):
        grids["mnq"] = synthetic.mnq_grid(seed=seed + 5000)
        sessions, _ = prop_bridge._sessions(grids, design)
        policies, _ = lucid.resolve_arm_policies(run_study.PARAM_GRID)
        lead, verdicts, *_ = prop_bridge._score(grids, sessions, design, generate_events, policies, 1, False)
        reasons = {a: [v, *why] for a, (v, why) in verdicts.items()}
        verdict = max((v for v, _ in verdicts.values()), key=lambda v: (v.startswith("CHANGE"), v == stats.INSUFFICIENT))
    return dict(seed=seed, verdict=verdict, reasons=reasons, arms=arms)


if __name__ == "__main__":
    share, levels, drift, first, count, out = sys.argv[1:]
    assert registry.alpha_for_study(1) == 0.05 and run_study.CONTROLS["B"] == 2000
    rows = [history(float(share), dict(gold=synthetic.MGC_SIGMA, calm=synthetic.CALM_SIGMA)[levels], s, float(drift))
            for s in range(int(first), int(first) + int(count))]
    json.dump(dict(share=float(share), levels=levels, drift=float(drift), rows=rows), open(out, "w"))
