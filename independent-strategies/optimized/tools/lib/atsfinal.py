"""ATS finalists: the selection study of a strategy's stage-1 grids (NQ + ES, every bar period), candidate settings as
ordinary runs at High (one-minute) fill resolution on NQ, ES, MNQ and MES, and their per-fill evaluation next to the
author's reference set-up.

A candidate is {root: {setting: value, "BarMinutes": n}}; the micros take their mini's settings."""
import json
import os
import pickle
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
import atsrun   # noqa: E402
import grids    # noqa: E402
import mkqueue  # noqa: E402
import sel      # noqa: E402
import study    # noqa: E402

MINI = {"NQ": "NQ", "MNQ": "NQ", "ES": "ES", "MES": "ES"}
INSTRUMENTS = ("NQ", "ES", "MNQ", "MES")
OUT = sel.S + "/opt/final"
_CACHE = {}


def reference(e):
    """The author's reference set-up as settings of the Optimized class (new settings at their defaults)."""
    d = dict(e["parity"])
    d.update(e["new_settings"])
    d.update(e.get("study") or {})            # the documented set-up where only the Optimized class's new settings can express it
    d.update(e.get("one_contract") or {})     # the author's classes that size themselves: one base unit, as every candidate
    d["BarMinutes"] = e["bar_value"]
    return d


def stage_ids(e, stage="s1"):
    return {r: [i for ids in atsrun.spec_ids(e, r, stage).values() for i in ids] for r in ("NQ", "ES")}


def ready(ident, stage="s1"):
    """(runs here, runs expected) of the stage's grids."""
    e = atsrun.entry(ident)
    ids = [i for v in stage_ids(e, stage).values() for i in v]
    return sum(os.path.exists(f"{sel.RUNS}/{i}/iterations.csv") for i in ids), len(ids)


def joint_of(tag):
    """For the classes whose orders often go out together (a reversal's close and entry, several entries): the optimizer's fills pay, for the share of them that is part
    of such an order, the impact of its size (opt/ats/joint.json, measured on the class's final runs; 2026-12-01). {} for every other class."""
    p = f"{sel.S}/opt/ats/joint.json"
    j = json.load(open(p)).get(tag) if os.path.exists(p) else None
    return {"size": {r: n for r, n in j["size"].items()}, "yscale": j["share"]} if j else {}


def stage_study(ident, stage="s1"):
    e = atsrun.entry(ident)
    t = atsrun.tag(e)
    key = (t, stage)
    if key in _CACHE:
        return _CACHE[key]
    ids = [i for v in stage_ids(e, stage).values() for i in v]
    have = [f"{sel.RUNS}/{i}/iterations.csv" for i in ids if os.path.exists(f"{sel.RUNS}/{i}/iterations.csv")]
    disk = f"{OUT}/cache/ats_{t}_{stage}.pkl"
    if os.path.exists(disk) and have and os.path.getmtime(disk) > max(os.path.getmtime(p) for p in have):
        _CACHE[key] = pickle.load(open(disk, "rb"))
        return _CACHE[key]
    g = {r: atsrun.load_stage1(e, r, stage) for r in ("NQ", "ES")}
    g = study.align(g)
    ref = reference(e)
    base = {c: ref[c] for c in g["NQ"].params.columns if c in ref}
    try:
        if g["NQ"].find(**base) is None:
            base = None
    except Exception:
        base = None
    o = None
    left = trades_too_rarely(g)                 # a market on which no set of the grid makes three trades a year (2026-11-30: the 67 family on ES) is left out of the choice
    if len(left) == len(g):
        raise ValueError(f"ATS_{t}_{stage}: no parameter set has 3 trades per year on every instrument; nothing to choose")
    gg = {r: x for r, x in g.items() if r not in left}
    for floor in (20, 10, 5, 3):                # 20 trades a year on every market; where no set of the grid has them (2026-11-30: 47_B), fewer, and the entry and page say so
        try:
            o = study.study(gg, slip="sel", baseline=base, label=f"ATS_{t}_{stage}", verbose=False, min_trades_per_year=floor, **joint_of(t))
            break
        except ValueError as err:
            if "trades per year on every instrument" not in str(err) or floor == 3:
                raise
    o["min_trades_per_year"] = floor
    if left:
        o["left_out"] = left
        o["_grids"] = g                         # a candidate's settings on the market left out: the same place of the lattice, as everywhere
        o["best_by_root"] = {r: sel.describe(x, o["best"]) for r, x in g.items()}
    os.makedirs(os.path.dirname(disk), exist_ok=True)
    pickle.dump(o, open(disk, "wb"))
    with open(f"{sel.S}/opt/reports/ATS_{t}_{stage}.txt", "w") as fh:
        fh.write(study.text(o) + "\n")
    with open(f"{sel.S}/opt/reports/ATS_{t}_{stage}.json", "w") as fh:
        json.dump({k: v for k, v in o.items() if not k.startswith("_")}, fh, indent=1, default=str)
    _CACHE[key] = o
    return o


def trades_too_rarely(g):
    """The markets on which no set of the grid makes three trades a year."""
    return [r for r, x in study.covered(g).items() if not (x.trades.sum(1) >= 3 * x.trades.shape[1] / sel.ANN).any()]


def left_out(e, stage="s1"):
    """The markets a stage study left out of the choice (trades_too_rarely), from its report."""
    p = f"{sel.S}/opt/reports/ATS_{atsrun.tag(e)}_{stage}.json"
    return (json.load(open(p)).get("left_out") or []) if os.path.exists(p) else []


def settings_of(o, i):
    out = {}
    for r, g in o["_grids"].items():
        d = {k: (v.item() if hasattr(v, "item") else v) for k, v in g.fixed.items()}
        d.update(sel.describe(g, i))
        for k, v in d.items():
            if isinstance(v, float) and 5e-10 < abs(v - round(v, 6)) < 2e-8:      # (the optimizer's own rounding, 29.6000000000052, stays)
                d[k] = round(v, 6)              # study._repeat_fixed
        out[r] = d
    return out


def run_id(e, name, inst):
    t = atsrun.tag(e)
    return f"aref1h_{t}_{inst}" if name == "reference" else f"afin1_{t}_{name}_{inst}"


def final_extra(e):
    """Spec fields of a final run: one-minute fills, except for a class that adds a data series (NinjaTrader refuses High
    fill resolution for multi-series strategies; such an entry says fill "Standard"), plus the entry's analyzer settings."""
    import copy
    x = {} if e.get("fill") == "Standard" else copy.deepcopy(grids.HIGH_1MIN)
    # NinjaTrader's own slippage off, as in every search run (the optimizer runner forces it to 0): costs are charged
    # afterwards by the study's cost model. Without this, a class whose SetDefaults say "Slippage = 2" had its final and
    # reference runs charged twice while its search runs were charged once (found 2026-11-29, 5 Enhanced).
    x.setdefault("base_settings", {})["Slippage"] = 0
    if e.get("base_settings"):
        x.setdefault("base_settings", {}).update(e["base_settings"])
    return x


def tenth(e, k, v):
    """A currency setting on the micro: one tenth; a whole number where the setting is one (2026-12-01: OpenAI03's 274 -> 27)."""
    x = float(v) / 10
    if x != int(x):
        f = [p for p in (atsrun.src(e), f"{sel.S}/opt/orig/accepted/cs/{e['cls']}.cs", f"{sel.S}/opt/atsopt/cs/{e['cls']}.cs") if os.path.exists(p)][0]
        if re.search(r"public\s+int\s+" + re.escape(k) + r"\b", open(f, encoding="utf-8-sig", errors="replace").read()):
            x = float(max(1, int(x + 0.5)))
    return x


def specs(e, name, cand, instruments=None):
    out = []
    for inst in instruments or e.get("instruments") or INSTRUMENTS:
        d = dict(cand[MINI[inst]])
        bar = int(d.pop("BarMinutes", e["bar_value"]))
        if inst != MINI[inst]:
            for k in e.get("micro_scale") or []:      # the author's classes: currency settings, one tenth on a micro
                if k in d:
                    d[k] = tenth(e, k, d[k])
        out.append(mkqueue.backtest(run_id(e, name, inst), e["cls"], atsrun.src(e), inst, bar, d, extra=final_extra(e)))
    if str(e["id"]).startswith("o-") and not e.get("no_basket"):     # the author's classes: one run over an instrument list (2026-11-30)
        import basket
        if basket.on():
            out = basket.merge(out)
    return out


def save(e, cands):
    os.makedirs(OUT, exist_ok=True)
    p = f"{OUT}/ATS_{atsrun.tag(e)}_candidates.json"
    old = json.load(open(p)) if os.path.exists(p) else {}
    old.update(cands)
    json.dump(old, open(p, "w"), indent=1, default=str)
    return old


def load(e):
    p = f"{OUT}/ATS_{atsrun.tag(e)}_candidates.json"
    return json.load(open(p)) if os.path.exists(p) else {}


def add_finalists(ident, stage="s1", extra=None, after=None, upload=True, with_reference=True):
    """Queue the stage's chosen set (named after the stage), the sets in extra ({name: index}) and the author's
    reference set-up as ordinary runs at High fill resolution on the four instruments."""
    import q
    e = atsrun.entry(ident)
    o = stage_study(ident, stage)
    picks = {stage: int(o["best"])}
    picks.update(extra or {})
    cands = {name: settings_of(o, int(i)) for name, i in picks.items()}
    if with_reference:
        ref = reference(e)
        per = e.get("per_instrument") or {}
        cands["reference"] = {i: {**ref, **(per.get(i) or {})} for i in ("NQ", "ES")}
    save(e, cands)
    sp = [s for name, c in cands.items() for s in specs(e, name, c)]
    # one market after the other: choosing another instrument costs the analyzer four seconds a run (2026-11-29)
    sp.sort(key=lambda s: INSTRUMENTS.index(str(s["instrument"]).split()[0]) if str(s["instrument"]).split()[0] in INSTRUMENTS else 9)
    ids = [s["run_id"] for s in q.read()]
    if after is None:
        fin = [i for i in ids if i.startswith(("fin1_", "afin1_", "aref1h_"))]
        after = fin[-1] if fin else None
    return picks, q.add(sp, after=after, upload=upload)


def table(ident, names=None, instruments=INSTRUMENTS, scenarios=("sel", "stress_base", "stress_cons")):
    import finals
    import parity
    e = atsrun.entry(ident)
    rows = []
    for name in (names or (["reference"] + [n for n in load(e) if n != "reference"])):
        for inst in instruments:
            rid = run_id(e, name, inst)
            if parity.meta(rid) is None or parity.valid(rid):
                continue
            rows.append((name, inst, rid, finals.evaluate(rid, costs=scenarios)))
    return rows


def show(ident, names=None, instruments=INSTRUMENTS, scenario="sel"):
    rows = table(ident, names, instruments, scenarios=(scenario, "stress_base", "stress_cons"))
    L = [f"ATS {ident}: per-fill evaluation at High fill resolution, costs '{scenario}'",
         f"{'candidate':10s} {'inst':4s} {'trades':>6s} {'gross':>6s} {'cost':>5s} {'net':>6s} {'$/day':>7s} {'sd':>6s} {'Sharpe':>6s} {'norm':>5s} {'rec.Sh':>6s} {'rec.$':>6s} {'maxDD':>8s} {'Calmar':>6s} {'stressB':>7s} {'stressC':>7s} {'unsup':>5s} {'apprx':>5s}"]
    for name, inst, rid, e in rows:
        s = e[scenario]
        L.append(f"{name:10s} {inst:4s} {s['trades']:6d} {s['gross/trade']:6.1f} {s['cost/trade']:5.1f} {s['net/trade']:6.1f} {s['usd/day']:7.0f} {s['sd/day']:6.0f} "
                 f"{s['sharpe']:6.2f} {s['sharpe_norm']:5.2f} {s['recent_sharpe']:6.2f} {s['recent_usd/day']:6.0f} {s['maxdd']:8.0f} {s['calmar']:6.2f} "
                 f"{e['stress_base']['sharpe']:7.2f} {e['stress_cons']['sharpe']:7.2f} {s['unsupported_trades']:5d} {s['approx_fills']:5d}")
    return "\n".join(L), rows
