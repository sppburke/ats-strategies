"""NinjaBot finalists: candidate settings from the selection studies, ordinary runs of each at High (one-minute) fill
resolution on NQ, ES, MNQ and MES, and their per-fill evaluation next to the vendor's own settings.

A candidate is {root: {setting: value}} with every setting of the Optimized class; the micros take their mini's."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import grids   # noqa: E402
import sel     # noqa: E402
import study   # noqa: E402

MINI = {"NQ": "NQ", "MNQ": "NQ", "ES": "ES", "MES": "ES"}
INSTRUMENTS = ("NQ", "ES", "MNQ", "MES")
OUT = sel.S + "/opt/final"
# the grids of each bot: stage -> (run ids NQ, run ids ES); a stage's earlier stages count as prior trials
STAGES = {
    "Trend": {"s1": (["opt_s1_Trend_NQ"], ["opt_s1_Trend_ES"]), "s2": (["opt_s2_Trend_NQ"], ["opt_s2_Trend_ES"]),
              "s3": (["opt_s3_Trend_NQ"], ["opt_s3_Trend_ES"]), "v3": (["opt_v3_Trend_NQ"], ["opt_v3_Trend_ES"])},
    "Momentum": {"s1": (["opt_s1_Momentum_NQ"], ["opt_s1_Momentum_ES"]), "s2": (["opt_s2_Momentum_NQ"], ["opt_s2_Momentum_ES"]),
                 "s3": (["opt_s3_Momentum_NQ"], ["opt_s3_Momentum_ES"]), "v3": (["opt_v3_Momentum_NQ"], ["opt_v3_Momentum_ES"])},
    "Impulse": {"s1": (["opt_s1_Impulse_NQ"], ["opt_s1_Impulse_ES"]), "s2": (["opt_s2_Impulse_NQ"], ["opt_s2_Impulse_ES"]),
                "s3": (["opt_s3_Impulse_NQ"], ["opt_s3_Impulse_ES"])},
    "Range": {"s1": (["opt_s1_Range_NQ"], ["opt_s1_Range_ES"]),
              "s2": (["opt_s2_Range_NQ_p01", "opt_s2_Range_NQ_p02"], ["opt_s2_Range_ES_p01", "opt_s2_Range_ES_p02"]),
              "s3": (["opt_s3_Range_NQ"], ["opt_s3_Range_ES"])},
    "Volatility": {"s1": (["opt_s1_Volatility_NQ"], ["opt_s1_Volatility_ES"]), "s2": (["opt_s2_Volatility_NQ"], ["opt_s2_Volatility_ES"]),
                   "s3": (["opt_s3_Volatility_NQ"], ["opt_s3_Volatility_ES"])},
}
_CACHE = {}


def have(ids):
    return all(os.path.exists(f"{sel.RUNS}/{i}/iterations.csv") for i in ids)


def stage_study(bot, stage, size=None, slip="sel", baseline=None):
    """The selection study of one stage (cached in memory and, for the plain case, in opt/final/cache). Earlier
    stages' sets are counted as prior trials. baseline: {setting: value} of a set to rank and compare (study.study)."""
    import pickle
    key = (bot, stage, json.dumps(size, sort_keys=True), slip, json.dumps(baseline, sort_keys=True, default=str))
    if key in _CACHE:
        return _CACHE[key]
    nq, es = STAGES[bot][stage]
    disk = f"{OUT}/cache/{bot}_{stage}.pkl" if size is None and slip == "sel" and baseline is None else None
    newest = max(os.path.getmtime(f"{sel.RUNS}/{i}/iterations.csv") for i in nq + es)
    if disk and os.path.exists(disk) and os.path.getmtime(disk) > newest:
        _CACHE[key] = pickle.load(open(disk, "rb"))
        return _CACHE[key]
    prior = 0
    for st, (a, _) in STAGES[bot].items():
        if st == stage:
            break
        if have(a):
            prior += sel.load(a, quiet=True).n
    g = {"NQ": sel.load(nq, quiet=True), "ES": sel.load(es, quiet=True)}
    o = study.study(g, slip=slip, label=f"{bot}_{stage}" + (f"_size{size}" if size else ""), verbose=False,
                    size=size, prior_trials=prior, baseline=baseline)
    if disk:
        os.makedirs(os.path.dirname(disk), exist_ok=True)
        pickle.dump(o, open(disk, "wb"))
        with open(f"{sel.S}/opt/reports/{bot}_{stage}.txt", "w") as fh:
            fh.write(study.text(o) + "\n")
        with open(f"{sel.S}/opt/reports/{bot}_{stage}.json", "w") as fh:
            json.dump({k: v for k, v in o.items() if not k.startswith("_")}, fh, indent=1, default=str)
    _CACHE[key] = o
    return o


def add_finalists(bot, stage, extra=None, after=None, upload=True):
    """Queue the stage's chosen set (named after the stage) and the sets in extra ({name: index}) as ordinary runs
    at High fill resolution on the four instruments; remember their settings."""
    import q
    o = stage_study(bot, stage)
    picks = {stage: int(o["best"])}
    picks.update(extra or {})
    cands = {name: settings_of(o, int(i)) for name, i in picks.items()}
    save(bot, cands)
    sp = [s for name, c in cands.items() for s in specs(bot, name, c)]
    ids = [s["run_id"] for s in q.read()]
    if after is None:
        fin = [i for i in ids if i.startswith("fin1_")]
        after = fin[-1] if fin else None
    return picks, q.add(sp, after=after, upload=upload)


def settings_of(o, i):
    """{root: every setting} of set i of a study (the grid's fixed settings plus the set's own)."""
    out = {}
    for r, g in o["_grids"].items():
        d = {k: (v.item() if hasattr(v, "item") else v) for k, v in g.fixed.items()}
        d.update(sel.describe(g, i))
        out[r] = d
    return out


def vendor(bot):
    return {r: dict(grids.VENDOR[bot]) for r in ("NQ", "ES")}


def run_id(bot, name, inst):
    return f"fin1_{bot}_{name}_{inst}" if name != "vendor" else f"vend1h_{bot}_{inst}"


def specs(bot, name, cand, instruments=INSTRUMENTS):
    return [grids.backtest(run_id(bot, name, i), bot, i, cand[MINI[i]], optimized=True, extra=grids.HIGH_1MIN) for i in instruments]


def save(bot, cands):
    """Remember the candidates of a bot: opt/final/<bot>_candidates.json ({name: {root: settings}})."""
    os.makedirs(OUT, exist_ok=True)
    p = f"{OUT}/{bot}_candidates.json"
    old = json.load(open(p)) if os.path.exists(p) else {}
    old.update(cands)
    json.dump(old, open(p, "w"), indent=1, default=str)
    return old


def load(bot):
    p = f"{OUT}/{bot}_candidates.json"
    return json.load(open(p)) if os.path.exists(p) else {}


def table(bot, names=None, instruments=INSTRUMENTS, scenarios=("sel", "stress_base", "stress_cons")):
    """Per-fill evaluation of every candidate that has run: rows of finals.evaluate results."""
    import finals
    import parity
    rows = []
    for name in (names or (["vendor"] + list(load(bot)))):
        for inst in instruments:
            rid = run_id(bot, name, inst)
            if parity.meta(rid) is None or parity.valid(rid):
                continue
            e = finals.evaluate(rid, costs=scenarios)
            rows.append((name, inst, rid, e))
    return rows


def show(bot, names=None, instruments=INSTRUMENTS, scenario="sel"):
    """Text table of the per-fill evaluation: one line per candidate and instrument (model costs `scenario`), with the
    two stress Sharpes. Returns (text, rows)."""
    rows = table(bot, names, instruments, scenarios=(scenario, "stress_base", "stress_cons"))
    L = [f"{bot}: per-fill evaluation at High fill resolution, costs '{scenario}' (stress: stop buffer 0.15 / 0.35 sigma, base / conservative spreads)",
         f"{'candidate':10s} {'inst':4s} {'trades':>6s} {'gross':>6s} {'cost':>5s} {'net':>6s} {'$/day':>7s} {'sd':>6s} {'Sharpe':>6s} {'norm':>5s} {'rec.Sh':>6s} {'rec.$':>6s} {'maxDD':>8s} {'Calmar':>6s} {'stressB':>7s} {'stressC':>7s} {'unsup':>5s} {'apprx':>5s}"]
    for name, inst, rid, e in rows:
        s = e[scenario]
        L.append(f"{name:10s} {inst:4s} {s['trades']:6d} {s['gross/trade']:6.1f} {s['cost/trade']:5.1f} {s['net/trade']:6.1f} {s['usd/day']:7.0f} {s['sd/day']:6.0f} "
                 f"{s['sharpe']:6.2f} {s['sharpe_norm']:5.2f} {s['recent_sharpe']:6.2f} {s['recent_usd/day']:6.0f} {s['maxdd']:8.0f} {s['calmar']:6.2f} "
                 f"{e['stress_base']['sharpe']:7.2f} {e['stress_cons']['sharpe']:7.2f} {s['unsupported_trades']:5d} {s['approx_fills']:5d}")
    return "\n".join(L), rows
