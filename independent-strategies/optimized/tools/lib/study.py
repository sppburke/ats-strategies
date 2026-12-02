"""Selection study of one strategy from its optimizer grids on several instruments (same parameter sets on each).

study(grids, ...) -> dict with the chosen set, its evidence and the alternatives; text(...) prints it.
Scores are Sharpe ratios of daily net P&L after costs; "norm" = each day divided by the average daily range before it.
"""
import math
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import sel  # noqa: E402
import fastpbo  # noqa: E402

def recent_from(g):
    """First year of the recent regime of a grid: its last sel.RECENT_YEARS calendar years."""
    return int(g.years.max()) - sel.RECENT_YEARS + 1


def _repeat_fixed(grids):
    """A numeric setting that varies on one instrument and has one value on another (the class's own limit leaves no second value there: 101v2's risk in points on ES, 2026-12-01): the other
    instrument's sets are repeated for every level, so that each level has its counterpart. The repeated values differ by 1e-9, which every setting handed on is rounded away from."""
    import numpy as np
    import pandas as pd
    grids = dict(grids)
    allc = {c for g in grids.values() for c in g.params.columns}
    for r in list(grids):
        g = grids[r]
        for c in sorted(allc - set(g.params.columns)):
            n = max(x.params[c].nunique() for x in grids.values() if c in x.params.columns)
            if c not in g.fixed or isinstance(g.fixed[c], (bool, str)) or n > 12:
                continue
            frames = []
            for k in range(n):
                f = g.params.copy()
                f[c] = float(g.fixed[c]) + k * 1e-9
                frames.append(f)
            rep = lambda a: np.concatenate([a] * n)
            g = sel.Grid(g.root, g.strategy, g.bars_period, pd.concat(frames, ignore_index=True), {k: v for k, v in g.fixed.items() if k != c}, rep(g.ticks), rep(g.fills), rep(g.trades), g.cal,
                         pd.concat([g.summary] * n, ignore_index=True), rep(g.hours), g.runs, rep(g.ftot))
            grids[r] = g
    return grids


NEAREST = {"Strategy85v3Optimized": {"EntrySpreadThreshold": 0.2, "ExitSpreadThreshold": 0.2}, "Strategy89Optimized": {"EntryOffsetTicks": 0.2}}


def _nearest_levels(grids):
    """Settings whose grids have different numbers of values on NQ and ES (85v3, 2026-12-01): every NQ value is matched with the ES value nearest to a fifth of it; an ES value that serves
    several NQ values is repeated, 1e-9 apart (every setting handed on is rounded away from that)."""
    import numpy as np
    import pandas as pd
    near = NEAREST.get(getattr(grids.get("NQ"), "strategy", None))
    if not near or "ES" not in grids:
        return grids
    grids = dict(grids)
    for c, ratio in near.items():
        a, b = grids["NQ"], grids["ES"]
        if c not in a.params.columns and c not in b.params.columns:          # held fixed on both markets (89's second grid, 2026-12-01)
            continue
        la, lb = sorted(a.params[c].unique()), np.array(sorted(b.params[c].unique()))
        if len(la) == len(lb):
            continue
        frames, rows, used = [], [], {}
        for v in la:
            j = int(np.argmin(np.abs(lb - v * ratio)))
            idx = np.flatnonzero(b.params[c].to_numpy() == lb[j])
            f = b.params.iloc[idx].copy()
            f[c] = float(lb[j]) + used.get(j, 0) * 1e-9
            used[j] = used.get(j, 0) + 1
            frames.append(f)
            rows.append(idx)
        o = np.concatenate(rows)
        grids["ES"] = sel.Grid(b.root, b.strategy, b.bars_period, pd.concat(frames, ignore_index=True), b.fixed, b.ticks[o], b.fills[o], b.trades[o], b.cal, b.summary.iloc[o].reset_index(drop=True),
                               b.hours[o], b.runs, b.ftot[o])
    return grids


def align(grids):
    """Order every grid's sets like the first one's. The same parameter combinations are matched by value; where the
    values of NUMERIC settings differ between instruments (tick distances scaled per instrument) they are matched by
    position on the lattice (the k-th value of a setting on one instrument is the k-th on the other): such a setting
    must vary over the same number of values on each instrument. Switches and named modes are matched by value only."""
    roots = list(grids)
    grids = _nearest_levels(_repeat_fixed(grids))
    g0 = grids[roots[0]]
    cols = list(g0.params.columns)
    out = {roots[0]: g0}

    def level_keys(g):
        lv = {c: ({v: i for i, v in enumerate(sorted(g.params[c].unique()))} if sel._ordinal(g.params[c]) else None) for c in cols}
        keys = [tuple(lv[c][v] if lv[c] is not None else v for c, v in zip(cols, row)) for row in g.params[cols].itertuples(index=False)]
        return keys, {c: (len(lv[c]) if lv[c] is not None else tuple(sorted(map(str, g.params[c].unique())))) for c in cols}

    for r in roots[1:]:
        g = grids[r]
        if sorted(g.params.columns) != sorted(cols):
            raise ValueError(f"{r}: varying settings differ: {list(g.params.columns)} vs {cols}")
        key0 = [tuple(row) for row in g0.params[cols].itertuples(index=False)]
        pos = {tuple(row): i for i, row in enumerate(g.params[cols].itertuples(index=False))}
        if any(k not in pos for k in key0):
            key0, n0 = level_keys(g0)
            keys, n1 = level_keys(g)
            if n0 != n1 or len(set(keys)) != len(keys) or len(keys) != len(key0):
                raise ValueError(f"{r}: the grids cannot be matched by value or by lattice position: levels {n1} vs {n0}")
            pos = {k: i for i, k in enumerate(keys)}
            if any(k not in pos for k in key0):
                raise ValueError(f"{r}: lattice positions missing")
        out[r] = grids[r].reorder(np.array([pos[k] for k in key0]), cols)
    return out


def series(g, slip=1.0, size=1, yscale=1.0):
    net = g.net(slip, size=size, yscale=yscale).astype(np.float64)
    rng = sel.avg_range(g.root, g.cal)
    return net, net / rng[None, :]


SHORT = "2025-06-01"        # grids whose trades all fall after this day are studied on the sessions from the first trade on


def covered(grids):
    """Grids of classes that need a series built from ticks (tick history from late November 2025) or whose events start late: the days before the first trade of any set on any market are cut off, so that
    trades a year, the half/half splits and the Sharpe ratios count the sessions on which the class could trade (reviews b15 and b17, 2026-12-01)."""
    import numpy as np
    first = None
    for g in grids.values():
        d = np.flatnonzero(g.trades.sum(0) > 0)
        if len(d):
            f = g.cal[d[0]]
            first = f if first is None or f < first else first
    if first is None or str(first)[:10] <= SHORT:
        return grids
    out = {}
    for r, g in grids.items():
        m = np.asarray(g.cal >= first)
        out[r] = sel.Grid(g.root, g.strategy, g.bars_period, g.params, g.fixed, g.ticks[:, m], g.fills[:, m], g.trades[:, m], g.cal[m], g.summary, g.hours, g.runs, g.ftot)
    return out


def study(grids, slip=1.0, baseline=None, min_trades_per_year=20, wf_min_train=2, verbose=True, label="", size=None, yscale=1.0,
          prior_trials=0):
    """grids: {root: Grid} (aligned here). baseline: {setting: value} of the reference set (must be in the grid) or None.
    The choice is sel.rule on the whole history: the eligible set with the best plateau score, where a set's score is
    its norm Sharpe averaged over the instruments, over the whole history and over its last three calendar years
    (equal weights), after costs at `slip`. The walk-forward and the cross-validation apply the same rule to their
    parts of the history. prior_trials: parameter sets tried on the same data before this grid was laid out (earlier
    stages); they count as trials in the deflated Sharpe ratio."""
    grids = covered(align(grids))
    roots = list(grids)
    g0 = grids[roots[0]]
    nb = sel.lattice(g0.params)
    net, norm, sh_full, sh_recent = {}, {}, {}, {}
    size = size or {}
    for r, g in grids.items():
        net[r], norm[r] = series(g, slip, size.get(r, 1), yscale)
        sh_full[r] = sel.sharpe(norm[r])
        sh_recent[r] = sel.sharpe(norm[r][:, g.years >= recent_from(g)])
    xs, yrs, trs, cals = [norm[r] for r in roots], [grids[r].years for r in roots], [grids[r].trades for r in roots], [grids[r].cal for r in roots]
    best, score, raw, enough = sel.rule(xs, yrs, trs, None, nb, min_trades_per_year)
    if best is None:
        raise ValueError(f"{label}: no parameter set has {min_trades_per_year} trades per year on every instrument; nothing to choose")
    cand = np.where(enough, score, -np.inf)
    out = {"label": label, "roots": roots, "n_sets": g0.n, "slip": slip, "vary": list(g0.params.columns),
           "best": best, "best_settings": sel.describe(g0, best), "score": float(score[best]), "raw": float(raw[best]),
           "enough": int(enough.sum()), "best_by_root": {r: sel.describe(grids[r], best) for r in roots},
           "size": {r: size.get(r, 1) for r in roots}, "yscale": yscale, "prior_trials": int(prior_trials),
           "recent_from": {r: recent_from(grids[r]) for r in roots}}
    b = None
    if baseline:
        b = g0.find(**baseline)
        out["baseline"] = b
        out["baseline_settings"] = sel.describe(g0, b) if b is not None else None
        if b is not None:
            out["baseline_score"] = float(score[b])
            out["baseline_rank"] = int((score > score[b]).sum()) + 1
    try:
        pj = fastpbo.pbo_rule(xs, yrs, trs, cals, nb, min_trades_per_year=min_trades_per_year)      # same numbers as sel.pbo_rule, from block sums
        out["pbo"] = {"pbo": pj[0], "median_oos_rank": pj[1], "oos_sharpe_of_choice": pj[2], "is_score_of_choice": pj[3], "splits": pj[4]}
    except Exception as e:
        out["pbo"] = {"error": str(e)}
    per = {}
    for k, (r, g) in enumerate(grids.items()):
        t = sel.table(net[r], g.trades)
        tn = sel.table(norm[r])
        rec = g.years >= recent_from(g)
        tr = sel.table(net[r][:, rec], g.trades[:, rec])
        d = {"sets_positive": float((t["total"] > 0).mean()), "median_sharpe": float(np.median(t["sharpe"])),
             "best": row(t, tn, tr, best, g), "by_year": sel.by_year(net[r][best], g.years).to_dict("records")}
        if b is not None:
            d["baseline"] = row(t, tn, tr, b, g)
            d["baseline_by_year"] = sel.by_year(net[r][b], g.years).to_dict("records")
            lo, mid, hi, p = sel.boot_sharpe(norm[r][best], norm[r][b])
            d["boot_vs_baseline"] = {"diff_5": lo, "diff_50": mid, "diff_95": hi, "p_better": p}
        # walk-forward: the rule applied to the years before each test year, on this instrument alone and on all
        for name, own in (("wf_own", True), ("wf_all", False)):
            try:
                oos, mask, choice = sel.walk_forward(xs, yrs, trs, k, nb, wf_min_train, min_trades_per_year, own=own)
                if not mask.any():
                    raise ValueError("no test year has enough history")
                oos_net = np.zeros(len(oos))
                for y, i in choice.items():
                    oos_net[g.years == y] = net[r][i, g.years == y]
                bt = sel.boot_sharpe(oos[mask]) if mask.sum() > 20 else (float("nan"),) * 3
                d[name] = {"sharpe_norm": float(sel.sharpe(oos[mask])), "net_ticks": float(oos_net[mask].sum()),
                           "usd_per_day": float(oos_net[mask].mean() * g.tick_value), "sharpe": float(sel.sharpe(oos_net[mask])),
                           "days": int(mask.sum()), "choices": {y: sel.describe(g0, i) for y, i in choice.items()},
                           "boot": dict(zip(("s5", "s50", "s95"), map(float, bt))),
                           "best_same_days": float(sel.sharpe(norm[r][best][mask])),
                           "median_same_days": float(np.median(sel.sharpe(norm[r][:, mask]))),
                           "baseline_same_days": float(sel.sharpe(norm[r][b][mask])) if b is not None else None}
            except Exception as e:  # too few years
                d[name] = {"error": str(e)}
        neff = sel.effective_trials(norm[r])
        tried = g.n + int(prior_trials)
        ds_all, sr0_all = sel.deflated_sharpe(norm[r][best], tn["sharpe"], tried)
        ds_eff, sr0_eff = sel.deflated_sharpe(norm[r][best], tn["sharpe"], neff)
        d["deflated"] = {"n_eff": neff, "trials": tried, "dsr_all_trials": ds_all, "max_sharpe_expected_all": sr0_all,
                         "dsr_eff_trials": ds_eff, "max_sharpe_expected_eff": sr0_eff}
        d["boot"] = dict(zip(("s5", "s50", "s95"), sel.boot_sharpe(norm[r][best])))
        # cost stress of the chosen set
        d["stress"] = {}
        for s in (0.0, 1.0, 2.0, "sel", "base", "conservative"):
            x = g.net(s).astype(np.float64)
            d["stress"][s] = {"sharpe": float(sel.sharpe(x[best])), "usd_per_day": float(x[best].mean() * g.tick_value),
                              "baseline_sharpe": float(sel.sharpe(x[b])) if b is not None else None}
        pf, cm = g.cost_per_fill(slip if isinstance(slip, str) else "sel")
        d["cost_per_fill"] = float((pf[best] * g.fills[best]).sum() / max(float(g.fills[best].sum()), 1e-9))
        per[r] = d
    out["per"] = per
    # the runners-up: best plateau scores that are not lattice neighbours of sets already listed
    order = np.argsort(-cand)
    top, used = [], set()
    for i in order:
        if not np.isfinite(cand[i]) or len(top) >= 8:
            break
        if i in used:
            continue
        top.append(int(i))
        used.update(nb[i])
        used.add(int(i))
    out["top"] = [{"i": i, "score": float(score[i]), "raw": float(raw[i]), "settings": sel.describe(g0, i),
                   **{f"sh_{r}": float(sh_full[r][i]) for r in roots}, **{f"shR_{r}": float(sh_recent[r][i]) for r in roots}} for i in top]
    # marginal effect of every setting: mean plateau score by value
    out["marginal"] = {c: {str(v): float(score[(g0.params[c] == v).to_numpy()].mean()) for v in sorted(g0.params[c].unique())}
                       for c in g0.params.columns}
    out["_grids"] = grids
    out["_score"] = score
    out["_net"], out["_norm"] = net, norm
    if verbose:
        print(text(out))
    return out


def row(t, tn, tr, i, g):
    return {"sharpe": float(t["sharpe"][i]), "sharpe_norm": float(tn["sharpe"][i]), "sortino": float(t["sortino"][i]),
            "ticks_per_day": float(t["mean"][i]), "usd_per_day": float(t["mean"][i] * g.tick_value),
            "maxdd_ticks": float(t["maxdd"][i]), "maxdd_usd": float(t["maxdd"][i] * g.tick_value), "calmar": float(t["calmar"][i]),
            "pf_days": float(t["pf"][i]), "trades": int(t["trades"][i]), "per_trade": float(t["per_trade"][i]),
            "days_traded": float(t["days_traded"][i]),
            "recent_sharpe": float(tr["sharpe"][i]), "recent_usd_per_day": float(tr["mean"][i] * g.tick_value),
            "recent_maxdd_usd": float(tr["maxdd"][i] * g.tick_value), "recent_trades": int(tr["trades"][i])}


def _f(d):
    return ", ".join(f"{k}={v:g}" if isinstance(v, float) else f"{k}={v}" for k, v in d.items())


def text(o):
    cost = f"commission + {o['slip']:g} tick per non-limit fill" if not isinstance(o["slip"], str) else f"model '{o['slip']}' (hourly half-spread, stop buffer, fees)"
    if any(v != 1 for v in o.get("size", {}).values()):
        cost += "; orders of " + ", ".join(f"{v} {r}" for r, v in o["size"].items()) + f" contracts pay the impact that size adds (x{o.get('yscale', 1):g}); all figures per contract"
    L = [f"=== {o['label']}  instruments {'+'.join(o['roots'])}  sets {o['n_sets']} (enough trades: {o['enough']})  costs: {cost}"]
    L.append(f"CHOSEN  #{o['best']}  plateau score {o['score']:.2f} (own {o['raw']:.2f})  {_f(o['best_settings'])}")
    for r in o["roots"][1:]:
        if o.get("best_by_root", {}).get(r) not in (None, o["best_settings"]):
            L.append(f"        on {r}: {_f(o['best_by_root'][r])}")
    if o.get("baseline") is not None:
        L.append(f"BASE    #{o['baseline']}  plateau score {o['baseline_score']:.2f}  rank {o['baseline_rank']}/{o['n_sets']}  {_f(o['baseline_settings'])}")
    elif "baseline" in o:
        L.append("BASE    not in the grid")
    for r in o["roots"]:
        d = o["per"][r]
        L.append(f"--- {r}: sets with positive net {d['sets_positive']:.0%}, median Sharpe {d['median_sharpe']:.2f}")
        for name in ("best", "baseline"):
            if name in d:
                x = d[name]
                rf = o.get("recent_from", {}).get(r, "")
                L.append(f"  {name:8s} Sharpe {x['sharpe']:.2f} (norm {x['sharpe_norm']:.2f}, since {rf}: {x['recent_sharpe']:.2f})  ${x['usd_per_day']:.0f}/day (since {rf}: ${x['recent_usd_per_day']:.0f})"
                         f"  maxDD ${x['maxdd_usd']:.0f}  Calmar {x['calmar']:.2f}  trades {x['trades']}  {x['per_trade']:.1f} ticks/trade  days traded {x['days_traded']:.0%}")
        L.append("  by year (net ticks/Sharpe): " + "  ".join(f"{y['year']}: {y['total']:.0f}/{y['sharpe']:.1f}" for y in d["by_year"]))
        if "baseline_by_year" in d:
            L.append("  baseline by year:           " + "  ".join(f"{y['year']}: {y['total']:.0f}/{y['sharpe']:.1f}" for y in d["baseline_by_year"]))
        for name in ("wf_own", "wf_all"):
            w = d[name]
            if "error" in w:
                L.append(f"  {name}: {w['error']}")
                continue
            base = f", baseline {w['baseline_same_days']:.2f}" if w["baseline_same_days"] is not None else ""
            L.append(f"  {name}: out-of-sample norm Sharpe {w['sharpe_norm']:.2f} (bootstrap 5/50/95%: {w['boot']['s5']:.2f} / {w['boot']['s50']:.2f} / {w['boot']['s95']:.2f}), plain {w['sharpe']:.2f}, ${w['usd_per_day']:.0f}/day over {w['days']} days; net {w['net_ticks']:.0f} ticks"
                     f"  [same days, with hindsight: final choice {w['best_same_days']:.2f}, grid median {w['median_same_days']:.2f}{base}]")
        q = d["deflated"]
        L.append(f"  deflated Sharpe: {q['dsr_all_trials']:.2f} against {q['trials']} trials" + (f" ({o['n_sets']} here + {o['prior_trials']} earlier)" if o.get("prior_trials") else "")
                 + f" (expected max of unskilled {q['max_sharpe_expected_all']:.2f}); {q['dsr_eff_trials']:.2f} against {q['n_eff']:.0f} effective trials of this grid")
        bt = d["boot"]
        L.append(f"  IN-SAMPLE bootstrap of the chosen set's norm Sharpe 5/50/95% (chosen on these same returns: not an estimate of what to expect): {bt['s5']:.2f} / {bt['s50']:.2f} / {bt['s95']:.2f}" + (
            f";  vs baseline: diff {d['boot_vs_baseline']['diff_5']:.2f}..{d['boot_vs_baseline']['diff_95']:.2f}, better in {d['boot_vs_baseline']['p_better']:.0%}" if "boot_vs_baseline" in d else ""))
        L.append(f"  cost stress (flat ticks per non-limit fill, or cost model -> Sharpe, $/day; the selection model charges {d['cost_per_fill']:.1f} ticks per such fill on average): " + "  ".join(
            f"{s}: {v['sharpe']:.2f}, ${v['usd_per_day']:.0f}" + (f" (base {v['baseline_sharpe']:.2f})" if v["baseline_sharpe"] is not None else "") for s, v in d["stress"].items()))
    p = o.get("pbo", {})
    if "error" in p:
        L.append(f"overfitting check: {p['error']}")
    elif p:
        L.append(f"overfitting check (the same rule applied inside {p['splits']} half/half splits of the history, all instruments): PBO {p['pbo']:.2f}; "
                 f"the in-sample choice lands at out-of-sample rank {p['median_oos_rank']:.0%} (in-sample score {p['is_score_of_choice']:.2f} -> out-of-sample Sharpe {p['oos_sharpe_of_choice']:.2f})")
    L.append("runners-up (distinct plateaus): ")
    for t in o["top"]:
        L.append(f"  #{t['i']:<5d} score {t['score']:.2f} own {t['raw']:.2f}  " + " ".join(f"{r} {t['sh_' + r]:.2f}/{t['shR_' + r]:.2f}" for r in o["roots"]) + "  " + _f(t["settings"]))
    L.append("mean plateau score by value of each setting:")
    for c, m in o["marginal"].items():
        L.append(f"  {c}: " + "  ".join(f"{k}: {v:.2f}" for k, v in m.items()))
    return "\n".join(L)
