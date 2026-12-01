"""Markdown pieces of the optimization reports, generated from the saved studies, candidates and result folders
(nothing is typed by hand except the verdict texts passed in).

final_scores(bot)       the pre-committed final comparison of every candidate that has run (High fill, per-fill costs):
                        F = mean over NQ and ES of 0.5 x norm Sharpe (whole history) + 0.5 x norm Sharpe (last 3 years)
settings_md(...)        vendor value next to the optimized value of every setting that differs
results_md(...)         per-instrument table of the vendor's settings and the chosen ones
evidence_md(...)        how the set was chosen: grid sizes, plateau, walk-forward, deflated Sharpe, overfitting check
capacity_md(...)        capsum summaries as a table"""
import json
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import capacity  # noqa: E402
import dcache    # noqa: E402
import finals    # noqa: E402
import grids     # noqa: E402
import mkqueue   # noqa: E402
import nbfinal   # noqa: E402
import parity    # noqa: E402
import sel       # noqa: E402

_E = {}


def no_trades(rid):
    """A run that ended properly without a single trade (it has no trade list; its result is zero, 2026-12-01)."""
    m = parity.meta(rid)
    return m is not None and m.get("status") == "no_trades"


def _zero(x):
    if isinstance(x, dict):
        return {k: _zero(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return type(x)(_zero(v) for v in x)
    if isinstance(x, np.ndarray):
        return np.zeros_like(x)
    if isinstance(x, (bool, str)) or x is None:
        return x
    if isinstance(x, (int, float, np.integer, np.floating)):
        return type(x)(0)
    return x


def _flat(rid, scenarios):
    """The evaluation of a run without trades: the one of another run on the same market and days, with every figure at zero."""
    m = parity.meta(rid)
    root = m["instrument"].split()[0]
    import glob
    for q in sorted(glob.glob(f"{parity.S}/results/afin1_*_{root}/meta.json")) + sorted(glob.glob(f"{parity.S}/results/aref1h_*_{root}/meta.json")):
        r = os.path.basename(os.path.dirname(q))
        o = parity.meta(r)
        if o and parity.valid(r) is None and o.get("from") == m.get("from") and o.get("to") == m.get("to"):
            e = dcache.get("eval", r, tuple(scenarios), lambda: finals.evaluate(r, costs=scenarios))
            z = {k: (v if k in ("root", "_cal") else {} if k == "exits" else _zero(v)) for k, v in e.items()}
            z["run_id"] = rid
            for sc in scenarios:
                z[sc]["by_year"] = {y: [0., 0.] for y in e[sc]["by_year"]}
            return z
    raise ValueError(f"{rid}: no run to take the calendar from")


def evaluate(rid, scenarios=("sel", "stress_base", "stress_cons", "base")):
    if rid not in _E:
        _E[rid] = _flat(rid, scenarios) if no_trades(rid) else dcache.get("eval", rid, tuple(scenarios), lambda: finals.evaluate(rid, costs=scenarios))
    return _E[rid]


def usable(rid):
    return parity.meta(rid) is not None and parity.valid(rid) is None


def none_priced(rid):
    """n when the run has n > 0 trades and the cost model could price none of them (its evaluation then holds zeros,
    which are not results); 0 otherwise."""
    if not usable(rid) or evaluate(rid)["sel"]["trades"]:
        return 0
    return len(sel.read_trades(rid))


def norm_sharpes(e):
    """(norm Sharpe of the whole history, norm Sharpe of the last three calendar years) of an evaluation's first scenario."""
    d, cal = np.asarray(e["_daily"], float), e["_cal"]
    x = d / sel.avg_range(e["root"], cal)
    rec = cal.year >= cal.year.max() - sel.RECENT_YEARS + 1

    def sharpe0(v):
        # A version with no trade in a period earned nothing in it: its Sharpe ratio there counts as zero, not as
        # undefined (finals.py uses the same convention for its recent-window figure). Added 2026-11-29 for ATS 159.
        return 0.0 if len(v) < 2 or np.ptp(v) == 0 else capacity._sharpe(v)
    return sharpe0(x), sharpe0(x[rec])


def final_scores(bot, names=None, run_id=None, minis=("NQ", "ES")):
    """{candidate: {"F": score, root: (full, recent), ...}} for the candidates whose runs on both minis are here."""
    run_id = run_id or (lambda name, inst: nbfinal.run_id(bot, name, inst))
    out = {}
    for name in names or (["vendor"] + list(nbfinal.load(bot))):
        ids = {r: run_id(name, r) for r in minis}
        if not all(usable(i) or no_trades(i) for i in ids.values()):
            continue
        d = {r: norm_sharpes(evaluate(i)) for r, i in ids.items()}
        d["F"] = float(np.mean([0.5 * a + 0.5 * b for a, b in d.values()]))
        out[name] = d
    return out


def scores_text(bot, **kw):
    sc = final_scores(bot, **kw)
    L = [f"{bot}: final comparison (High fill, costs 'sel'): F = mean over NQ, ES of (norm Sharpe whole history + last 3 years)/2"]
    for name, d in sorted(sc.items(), key=lambda kv: -kv[1]["F"]):
        L.append(f"  {name:10s} F {d['F']:6.2f}   " + "  ".join(f"{r} {d[r][0]:.2f}/{d[r][1]:.2f}" for r in d if r != "F"))
    return "\n".join(L), sc


def vendor_settings(bot):
    """Every setting of the Optimized class at the vendor's values (the class's untouched defaults; hours on the Central clock)."""
    d = {p["name"]: p["default"] for p in mkqueue.parse_all(grids.OSRC[bot])}
    d.update(grids.VENDOR[bot])
    return d


def _v(v):
    if isinstance(v, (bool, np.bool_)):
        return "on" if v else "off"
    if isinstance(v, str):
        return {"true": "on", "false": "off"}.get(v.lower(), v)
    f = float(v)
    if f == int(f):
        return str(int(f))
    s = f"{f:g}"
    return s if abs(float(s) - f) <= 1e-13 * max(1.0, abs(f)) else f"{f:.15g}"      # a value as it was run (29.6000000000052), not a rounded one


import deliver    # noqa: E402

time_of_day = deliver.time_of_day


def _vp(p, v):
    """A setting's value as the tables show it. Of a date-and-time setting only the time of day is shown: the Analyzer
    returns such a value with the date of the run in front, and only the time of day is used by the classes."""
    if p and p.get("type") == "DateTime":
        return time_of_day(v) or _v(v)
    return _v(v)


def settings_md(bot, cand, display=True, base=None, plist=None, labels=("Vendor", "Optimized"), extra_rows=()):
    """Markdown table: the settings whose optimized value differs from the reference's (NQ's and ES's when those
    differ). plist/base: the class's settings and the reference values when it is not a NinjaBot class.
    extra_rows: [(label, reference, NQ value, ES value)] put first (e.g. the bar period)."""
    plist = plist or mkqueue.parse_all(grids.OSRC[bot])
    ven = base or vendor_settings(bot)
    rows = list(extra_rows)
    for p in plist:
        n = p["name"]
        if n not in ven:
            continue
        a, b, c = _vp(p, ven[n]), _vp(p, cand["NQ"].get(n, ven[n])), _vp(p, cand["ES"].get(n, ven[n]))
        if a == b == c:
            continue
        rows.append((f"{p['display']} (`{n}`)" if display and p["display"] != n else f"`{n}`", a, b, c))
    same = all(b == c for _, _, b, c in rows)
    head = f"| Setting | {labels[0]} | {labels[1]} |" if same else f"| Setting | {labels[0]} | {labels[1]} NQ / MNQ | {labels[1]} ES / MES |"
    L = [head, "|---|---|---|" + ("" if same else "---|")]
    for label, a, b, c in rows:
        L.append(f"| {label} | {a} | {b} |" + ("" if same else f" {c} |"))
    return "\n".join(L)


def _money(x):
    """Whole dollars; an amount that is not zero and would round to zero keeps one decimal (two below five cents), so that
    a small loss does not print as "−$0"."""
    if not np.isfinite(x):
        return "n/a"
    a = abs(x)
    t = f"{a:,.0f}"
    if t == "0" and a > 0:
        t = f"{a:.1f}" if a >= 0.05 else f"{a:.2f}"
        if float(t) == 0:
            return "$0"
    return f"−${t}" if x < 0 and t != "0" else f"${t}"


def _num(x, nd=2):
    return "n/a" if x is None or not np.isfinite(x) else f"{x:.{nd}f}".replace("-", "−")


def results_md(rows, scenario="sel"):
    """rows: [(label, instrument, run_id)]. One line each: the one-contract per-fill evaluation."""
    L = ["| Version | Instr. | Trades priced | Gross ticks/trade | Cost ticks/trade | Net ticks/trade | Net $/day | Daily sd of net $ | Sharpe | Sharpe since 2024 | $/day since 2024 | Max drawdown | Sharpe, stop-stress / conservative-stress costs | Sharpe, full-impact sensitivity |",
         "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for label, inst, rid in rows:
        if not usable(rid):
            L.append(f"| {label} | {inst} | not run | | | | | | | | | | | |")
            continue
        e = evaluate(rid)
        s = e[scenario]
        L.append(f"| {label} | {inst} | {s.get('priced_trades', s['trades']):,} | {_num(s['gross/trade'], 1)} | {_num(s['cost/trade'], 1)} | {_num(s['net/trade'], 1)} | {_money(s['usd/day'])} | {_money(s['sd/day'])} | "
                 f"{_num(s['sharpe'])} | {_num(s['recent_sharpe'])} | {_money(s['recent_usd/day'])} | {_money(s['maxdd'])} | {_num(e['stress_base']['sharpe'])} / {_num(e['stress_cons']['sharpe'])} | {_num(e['base']['sharpe'])} |")
    return "\n".join(L)


def years_md(rows, scenario="sel"):
    """Net USD per calendar year (Sharpe in brackets) of each run."""
    ev = [(label, inst, evaluate(rid)) for label, inst, rid in rows if usable(rid)]
    years = sorted({y for _, _, e in ev for y in e[scenario]["by_year"]})
    L = ["| Version | Instr. | " + " | ".join(str(y) for y in years) + " |", "|---|---|" + "---:|" * len(years)]
    for label, inst, e in ev:
        by = e[scenario]["by_year"]
        L.append(f"| {label} | {inst} | " + " | ".join(f"{_money(by[y][0])} ({_num(by[y][1], 1)})" if y in by else "" for y in years) + " |")
    return "\n".join(L)


def evidence_md(o, roots=("NQ", "ES"), chosen="the chosen setting", stages=True):
    """The selection evidence of a study (its dict or the saved JSON). chosen: how the study's pick is called.
    stages=False: the study is the only grid of its strategy (no earlier stages to name)."""
    L = [f"- Grid: {o['n_sets']:,} settings combinations per instrument ({o['enough']:,} with at least 20 trades per 252 sessions on average on both)"
         + (f", after {o['prior_trials']:,} tried in earlier stages" if o.get("prior_trials") else "") + "."]
    for r in roots:
        d = o["per"][str(r)] if str(r) in o["per"] else o["per"][r]
        b = d["best"]
        positive = round(d["sets_positive"] * o["n_sets"])
        L.append(f"- **{r}** (optimizer run, Standard fills, model costs). {positive:,} of {o['n_sets']:,} combinations ({d['sets_positive']:.2%}) ended with a net profit. "
                 f"The median Sharpe was {_num(d['median_sharpe'])}. For {chosen}, Sharpe was {_num(b['sharpe'])} ({_num(b['recent_sharpe'])} since {o.get('recent_from', {}).get(str(r), '2024')}), "
                 f"with {_money(b['usd_per_day'])}/day, {b['trades']:,} trades and {_num(b['per_trade'], 1)} ticks net per trade.")
        for name, what in (("wf_own", "chosen each year, within this grid, from this instrument's earlier years; each combination's cost inputs come from its whole run"), ("wf_all", "chosen each year, within this grid, from both instruments' earlier years; each combination's cost inputs come from its whole run")):
            w = d[name]
            if "error" in w:
                continue
            L.append(f"  - Walk-forward ({what}): Sharpe in the years that followed {_num(w['sharpe'])} (range-normalized {_num(w['sharpe_norm'])}, 90% bootstrap interval {_num(w['boot']['s5'])} to {_num(w['boot']['s95'])}), {_money(w['usd_per_day'])}/day over {w['days']:,} days.")
        q = d["deflated"]
        trials = "this grid and earlier stages" if stages and o.get("prior_trials") else "this grid"
        L.append(f"  - The deflated Sharpe ratio is {_num(q['dsr_all_trials'])}. This is the model-based probability that the true Sharpe exceeds the expected maximum Sharpe "
                 f"of {q['trials']:,} unskilled trials. The model treats the settings from {trials} as independent trials and estimates the spread of Sharpe ratios from the current grid.")
    p = o.get("pbo", {})
    if p and "error" not in p:
        L.append(f"- The overfitting check applied the same selection rule inside {p['splits']} half/half splits of the history. The probability of backtest overfitting was {_num(p['pbo'])}. "
                 f"The median out-of-sample percentile of the settings chosen in sample was {p['median_oos_rank']:.0%} across those splits.")
    return "\n".join(L)


COST_LABEL = {"sel": "main", "sel x0.5": "half impact", "base": "full impact", "conservative": "conservative"}


def capacity_md(rows, scenarios=(("sel", 1.0), ("sel", 0.5)), what="Version"):
    """rows: [(label, instrument, run_id)] -> table of the immediate-execution capacity summary. A run without a
    profitable size shows no Sharpe ratio and no capital for it."""
    import capsum
    L = [f"| {what} | Instr. | Costs | Net $/day at 1 contract | Sharpe at 1 | Break-even extra slippage (ticks/side) | Most net $/day among the sizes searched | at N contracts | Sharpe at that N | Capital carried at that N | N keeping 90% of the one-contract Sharpe | N keeping 2/3 | N within the participation limit |",
         "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for label, inst, rid in rows:
        if not usable(rid):
            continue
        s = dcache.get("capsum", rid, tuple(scenarios), lambda: capsum.summary(rid, scenarios=scenarios))
        if none_priced(rid):        # no trade of the run could be priced: there is no figure, and a zero would read as one
            L += [f"| {label} | {inst} | {COST_LABEL.get(name, name)} |" + " n/a |" * 10 for name in s]
            continue
        for name, d in s.items():
            some = d["N_profit"] >= 1
            L.append(f"| {label} | {inst} | {COST_LABEL.get(name, name)} | {_money(d['one']['usd/day'])} | {_num(d['one']['sharpe'])} | {_num(d['break-even extra slippage per side (ticks)'], 1)} | "
                     f"{_money(d['usd/day at N_profit'])} | {d['N_profit']} | {_num(d['sharpe at N_profit']) if some else 'n/a'} | {_money(d['aum at N_profit']) if some else 'n/a'} | {d['N90']} | {d['N67']} | {d['N participation']} |")
    return "\n".join(L)


if __name__ == "__main__":
    bot = sys.argv[1]
    print(scores_text(bot)[0])
