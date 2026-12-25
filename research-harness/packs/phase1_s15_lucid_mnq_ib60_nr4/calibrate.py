"""Synthetic-only paired lifecycle screen. Run from this pack."""

import argparse
import csv
import signal
import time
from pathlib import Path
import numpy as np
from strategy import PARAM_GRID, ARM_POLICIES, generate_events
from synthetic import MNQ, ERAS, history
from replay import synchronized
from harness import stats, lucid_bridge as lb, studies
from harness.registry import alpha_for_study
from run_study import B, STRIDE, HORIZON, SEED

STOCK = "incumbent_v9"
CONTROL = "policy_only"
SCENARIOS = ("base", *lb.MANDATORY_STRESSES, "measured_1", "target_first")
POL = lb.resolve_arm_policies(PARAM_GRID, arm_policies=ARM_POLICIES)[0]
POL[STOCK] = lb.lucid_phase1_policy()
ALPHA = alpha_for_study(13)
assert studies.FRICTION_VERSION == 4 and B == 6000 and STRIDE == 21


def years(offset, n, L, starts):
    # Draw the entire circular-block era exactly as in era_bootstrap_paths.
    # Sample common starts without replacement inside each replicate.
    eras = stats.circular_block_indices(n, L, n, B, SEED)
    step = np.arange(0, n, STRIDE)
    rng = np.random.default_rng(SEED + L + n)
    which = rng.random((B, len(step))).argsort(axis=1)[:, :starts]
    idx = (step[which, None] + np.arange(HORIZON)) % n
    return (eras[np.arange(B)[:, None, None], idx] + offset).reshape(-1, HORIZON)


def score(g, world, seed, draws):
    t0 = time.monotonic()
    A = lb.compute_yardstick(g)
    tapes = {STOCK: lb.build_phase1_tape(g, A, None, mode="incumbent")}
    for arm, params in PARAM_GRID.items():
        events = generate_events(g, MNQ, params)
        tapes[arm] = (
            lb.build_phase1_tape(g, A, events, mode="composite") if len(events) else tapes[STOCK]
        )
    rows = []
    for scenario in SCENARIOS:
        sc = lb.SCENARIOS[scenario]
        priced = {}
        for arm, (eo, E, flags, names) in tapes.items():
            if arm == CONTROL:
                priced[arm] = priced[STOCK]
                continue
            P, ev, _ = lb.price_phase1_tape(g, A, eo, E, flags, names, sc, warmup_end_date=g.dates[180])
            for k in np.flatnonzero(flags == 0):
                day = E[eo[int(E[k, 0])] : eo[int(E[k, 0]) + 1]]
                assert np.all(day[day[:, 2] <= 3, 1] > E[k, 6])
                assert P[k, 1] <= 1105
            priced[arm] = P, ev
        for (era, L), y in draws.items():
            if L != 21 and scenario != "base":
                continue
            cash = {"no_trade": np.zeros(B)}
            cell = {}
            for arm, (eo, E, flags, names) in tapes.items():
                P, ev = priced[arm]
                pol = POL[arm]._replace(
                    lucid_eval_fee=float(sc["eval_fee"]), real_rt_fee=float(sc["rt_fee"])
                )
                args = (A, eo, E, P, ev, pol)
                if arm == STOCK:
                    result = lb.simulate_fleet_batch(y, *args)[:, [0, 7, 10, 16]]
                else:
                    result = synchronized(y, *args)
                    check = lb.simulate_fleet_batch(y[:32], *args)[:, [0, 7, 10, 16]]
                    np.testing.assert_allclose(result[:32], check, rtol=0, atol=1e-8)
                c, w, r, pays = result.T
                cash[arm] = c.reshape(B, -1).mean(axis=1)
                count = len(w) // 20
                offset, n = ERAS[era - 1]
                ids = slice(eo[offset], eo[offset + n])
                pick = flags[ids] == 0
                cell[arm] = dict(
                    history=seed,
                    world=world,
                    scenario=scenario,
                    era=era,
                    L=L,
                    B=B,
                    stride=STRIDE,
                    starts=len(y) // B,
                    arm=arm,
                    mean=c.mean(),
                    day=c.mean() / 252,
                    worst5_outlay=5000.0 - np.partition(w, count)[:count].mean(),
                    p_ruin=r.mean(),
                    zero_payout=(pays == 0).mean(),
                    sd=c.std(),
                    events=pick.sum(),
                    gross_points=P[ids, 2][pick].sum(),
                )
            for ref, key in ((STOCK, "inc"), (CONTROL, "policy"), ("no_trade", "zero")):
                family = [a for a in PARAM_GRID if a != ref]
                rw = stats.romano_wolf_max_t(np.column_stack([cash[a] - cash[ref] for a in family]))
                for arm, row in cell.items():
                    delta = cash[arm] - cash[ref]
                    row["delta_" + key] = delta.mean()
                    row["p_" + key] = rw["p_adj"][family.index(arm)] if arm in family else 1.0
                    row["lower_" + key] = rw["lower"][family.index(arm)] if arm in family else 0.0
                    row["upper_" + key] = np.quantile(delta, 0.95)
            rows.extend(cell.values())
    print(
        seed,
        world,
        "seconds",
        round(time.monotonic() - t0, 2),
        [round(r["mean"]) for r in rows if r["L"] == 21 and r["scenario"] in ("base", "half_edge")],
        flush=True,
    )
    return rows


WORLDS = dict(Main=(0.524, 0.24), Strong=(0.524, 0.60), SleeveNull=(0.524, 0.0), Null=(-1.0, 0.0))


def run(histories=12):
    # Leave time for summary generation even on a busy worker. Each complete
    # history is flushed separately, so a cutoff cannot mix partial worlds.
    signal.alarm(690)
    start = time.monotonic()
    draws = {(i, L): years(off, n, L, 1) for i, (off, n) in enumerate(ERAS, 1) for L in (21, 63)}
    path = Path("reports/metrics.csv")
    with path.open("w") as f:
        writer = None
        for seed in range(56101, 56101 + histories):
            if seed > 56101:
                elapsed = time.monotonic() - start
                if elapsed + 1.05 * elapsed / (seed - 56101) > 680:
                    print("Budget exhausted before next paired history")
                    break
            block = []
            for world, model in WORLDS.items():
                g = history(seed, *model)
                rows = score(g, world, seed, draws)
                if writer is None:
                    writer = csv.DictWriter(f, fieldnames=list(rows[0]))
                    writer.writeheader()
                block.extend(rows)
                print("elapsed", time.monotonic() - start, flush=True)
                del g
            writer.writerows(block)
            f.flush()
    signal.alarm(0)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--histories", type=int, choices=range(1, 13), default=12)
    run(parser.parse_args().histories)
