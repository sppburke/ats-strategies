"""Reproducible paired synthetic screen. No external bars, ledger or registry."""
import os
import signal
import time
from pathlib import Path
import json

os.environ.setdefault("NUMBA_NUM_THREADS", "4")
os.environ["NUMBA_CACHE_DIR"] = "/tmp/x05numba"
import numpy as np
from harness import lucid_bridge as bridge, stats, studies
from harness.instruments import load_instrument
from harness.registry import alpha_for_study
from strategy import PARAM_GRID, ARM_POLICIES, generate_events
from run_study import SEED, B, BOOTSTRAP_STRIDE, HORIZON, STUDY_S
from synthetic_data import WARMUP, ERAS, bars
from sync_batch import batch, reference

INC, POL = "incumbent_v9", "policy_only"
MNQ = load_instrument("MNQ")
WORLDS = {"Main": .032, "Strong": .090, "Null": 0., "SleeveNull": 0.}
SCENARIOS = ("base", *bridge.MANDATORY_STRESSES, "measured_1", "target_first")
SLEEVES = [arm for arm in PARAM_GRID if arm != POL]
REPORTS = Path(__file__).resolve().parent / "reports"
ALPHA = alpha_for_study(STUDY_S)
TREND = (.064, .075)


def paths(L, k):
    """Sample balanced starts inside B independent full circular era draws.

    Each sampled column has the same marginal as a uniformly chosen bridge
    start. The within-draw means have extra Monte Carlo variance for k<K.
    """
    panels = []
    for n, offset in zip(ERAS, (WARMUP, WARMUP+ERAS[0])):
        redrawn = stats.circular_block_indices(n, L, n, B, SEED)
        start = np.arange(0, n, BOOTSTRAP_STRIDE)
        ids = (np.arange(B)[:,None] + np.arange(k)*len(start)//k) % len(start)
        pos = (start[ids][:,:,None]+np.arange(HORIZON)) % n
        panels.append(redrawn[np.arange(B)[:,None,None],pos].reshape(-1,HORIZON)+offset)
    return np.vstack(panels)


def summarize(raw, k, world, seed, scenario, L):
    rows = []
    for i, n in enumerate(ERAS):
        values = {a: r[i*B*k:(i+1)*B*k] for a,r in raw.items()}
        values["no_trade"] = np.zeros_like(values[INC])
        means = {a: r[:,0].reshape(B,k).mean(axis=1) for a,r in values.items()}
        stats_by_arm = {}
        for arm, data in values.items():
            cash, outlay, payouts, ruined = data.T
            row = stats.annual_outcomes(cash, payouts, ruined, outlay)
            row.update(world=world, history=seed, scenario=scenario, L=L, arm=arm,
                       era=i+1, n=n, B=B, k=k, stride=BOOTSTRAP_STRIDE,
                       daily=row["mean"]/HORIZON, sd=float(cash.std()))
            for tag, base in (("stock", INC), ("policy",POL), ("zero","no_trade")):
                row["delta_"+tag] = float((means[arm]-means[base]).mean())
            stats_by_arm[arm] = row
        for tag, base in (("stock",INC), ("policy",POL), ("zero","no_trade")):
            group = SLEEVES if base == POL else list(PARAM_GRID)
            rw = stats.romano_wolf_max_t(np.column_stack([means[a]-means[base] for a in group]))
            for j,a in enumerate(group):
                stats_by_arm[a]["p_"+tag] = float(rw["p_adj"][j])
                stats_by_arm[a]["lower_"+tag] = float(rw["lower"][j])
        rows.extend(stats_by_arm.values())
    return rows


def run(seed, world, panels):
    start = time.monotonic()
    grid = bars(seed, (0.,0.) if world=="Null" else TREND, WORLDS[world])
    A = bridge.compute_yardstick(grid)
    tape = {INC: bridge.build_phase1_tape(grid,A,None,mode="incumbent")}
    for arm, params in PARAM_GRID.items():
        gen = generate_events(grid,MNQ,params)
        if arm == POL:
            assert gen.size == 0
            tape[arm] = tape[INC]
        else:
            tape[arm] = bridge.build_phase1_tape(grid,A,gen,mode="composite")
    rows = []
    for sc in SCENARIOS:
        config = bridge.SCENARIOS[sc]
        raw = {}
        raw63 = {}
        for arm in (INC, POL, *SLEEVES):
            eo, E, flags, names = tape[arm]
            if arm == POL:
                P, ev = incumbent_price
            else:
                P, ev, _ = bridge.price_phase1_tape(grid,A,*tape[arm],config,
                                                      warmup_end_date=grid.dates[WARMUP])
                if arm == INC:
                    incumbent_price = P, ev
            policy = bridge.lucid_phase1_policy(**ARM_POLICIES.get(arm, {}),
                          eval_fee=config["eval_fee"],real_rt_fee=config["rt_fee"])
            fn = reference if arm == INC else batch
            args = (A,eo,E,P,ev,policy)
            if sc == "target_first" and arm in (INC,POL):
                # Legacy MNQ _walk always uses stop priority for incumbents.
                raw[arm] = saved[arm][:,:]
            else:
                raw[arm] = fn(panels[21], *args)
            if sc == "base":
                raw63[arm] = fn(panels[63], *args)
        if sc == "base":
            saved = raw
            rows.extend(summarize(raw63, len(panels[63])//(2*B), world, seed, sc, 63))
        rows.extend(summarize(raw, len(panels[21])//(2*B), world, seed, sc, 21))
    spent = time.monotonic()-start
    print(seed,world,round(spent,2),[round(np.mean([r['mean'] for r in rows if r['arm']==INC and
          r['scenario']==s and r['L']==21])) for s in ('base','half_edge')],flush=True)
    return dict(seed=seed,world=world,seconds=spent,rows=rows,
                events={a:int((tape[a][2]==0).sum()) for a in PARAM_GRID})


if __name__ == "__main__":
    assert studies.FRICTION_VERSION == 4
    # Leave the previous complete run intact if the host becomes overloaded.
    signal.alarm(700)
    t0 = time.monotonic()
    panels = {L:paths(L,1) for L in (21,63)}
    partial = REPORTS/"histories.partial.jsonl"
    with partial.open("w") as out:
        for world in WORLDS:
            for seed in range(50290,50302):
                result = run(seed,world,panels)
                result["cumulative_seconds"] = time.monotonic()-t0
                print(json.dumps(result,allow_nan=False),file=out,flush=True)
    partial.replace(REPORTS/"histories.jsonl")
