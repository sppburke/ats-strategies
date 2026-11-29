"""TS4: the four time slots were optimized one at a time (opt_s1k<k>_TS4_<root>: stop, target factor, EMA period,
Reverse). Target factor, EMA period and Reverse are shared by all slots, the stop is per slot. Here: for every shared
triple, each slot's best stop (plateau over the stop values) and whether the slot earns its place; the combined daily
series is the sum over the slots kept (slots do not overlap unless a trade is still open at the next slot's time: the
final check is an ordinary run of the combined settings)."""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import sel    # noqa: E402
import study  # noqa: E402

SHARED = ["TargetFactor", "EMAPeriod", "Reverse"]
VENDOR_MINUTE = {1: 56, 2: 22, 3: 30, 4: 48}   # the vendor's entry minutes on the Central clock (07:56, 08:22, 08:30, 09:48)


def load(roots=("NQ", "ES"), slots=(1, 2, 3, 4), slip="sel", stage="s1", fix=None):
    """fix: {slot: {setting: value}} keeps only the sets of a slot's grid with those values (e.g. the vendor's entry
    minute out of the minutes stage 2 tried)."""
    data = {}
    for k in slots:
        g = {r: sel.load(f"opt_{stage}k{k}_TS4_{r}", quiet=True) for r in roots}
        for c, v in ((fix or {}).get(k) or {}).items():
            g = {r: x.subset(np.isclose(x.params[c].astype(float), float(v))) for r, x in g.items()}
        g = study.align(g)
        data[k] = {}
        for r in roots:
            net, norm = study.series(g[r], slip)
            data[k][r] = {"g": g[r], "net": net, "norm": norm}
    return data


def score(norms, years):
    """Mean over instruments of half the full-history Sharpe and half the Sharpe of the last three years (norm series)."""
    return float(np.mean([0.5 * sel.sharpe(x) + 0.5 * sel.sharpe(x[y > y.max() - sel.RECENT_YEARS]) for x, y in zip(norms, years)]))


def combine(data, roots=("NQ", "ES"), min_slot_score=0.0):
    """For every combination of the shared settings: each slot's best own settings (its stop, and its entry minute
    where the grid varies it) by plateau score over the slot's own lattice, the slots kept (plateau score above
    min_slot_score) and the statistics of their sum."""
    rows = []
    g0 = data[min(data)][roots[0]]["g"]
    shared = [c for c in SHARED if c in g0.params.columns]
    for combo in g0.params[shared].drop_duplicates().itertuples(index=False):
        pick, total = {}, {r: 0.0 for r in roots}
        tot_norm = {r: 0.0 for r in roots}
        for k, d in data.items():
            g = d[roots[0]]["g"]
            own = [c for c in g.params.columns if c not in shared]
            m = np.ones(g.n, bool)
            for c, v in zip(shared, combo):
                col = g.params[c]
                m &= np.asarray(np.isclose(col.astype(float), float(v)) if col.dtype.kind in "fiu" else (col == v))
            idx = np.flatnonzero(m)
            sc = np.array([score([d[r]["norm"][i] for r in roots], [d[r]["g"].years for r in roots]) for i in idx])
            sm = sel.smooth(sc, sel.lattice(g.params.iloc[idx][own].reset_index(drop=True)))
            j = int(np.argmax(sm))
            keep = sm[j] > min_slot_score
            mine = {c: (v.item() if hasattr(v, "item") else v) for c, v in g.params.iloc[idx[j]][own].items()}
            per_root = {r: {c: (v.item() if hasattr(v, "item") else v) for c, v in d[r]["g"].params.iloc[idx[j]][own].items()} for r in roots}
            pick[k] = {"own": mine, "per_root": per_root, "score": float(sm[j]), "raw": float(sc[j]), "keep": bool(keep), "i": int(idx[j])}
            if keep:
                for r in roots:
                    total[r] = total[r] + d[r]["net"][idx[j]]
                    tot_norm[r] = tot_norm[r] + d[r]["norm"][idx[j]]
        kept = [k for k in pick if pick[k]["keep"]]
        row = dict(zip(shared, [v.item() if hasattr(v, "item") else v for v in combo]))
        row.update(slots=kept, own={k: pick[k]["own"] for k in pick}, slot_scores={k: round(pick[k]["score"], 2) for k in pick},
                   _pick=pick)
        if kept:
            yrs = [data[kept[0]][r]["g"].years for r in roots]
            row["score"] = score([tot_norm[r] for r in roots], yrs)
            for r in roots:
                g = data[kept[0]][r]["g"]
                row[f"sharpe_{r}"] = float(sel.sharpe(total[r]))
                row[f"recent_{r}"] = float(sel.sharpe(total[r][g.years > g.years.max() - sel.RECENT_YEARS]))
                row[f"usd_day_{r}"] = float(np.mean(total[r]) * g.tick_value)
        else:
            row["score"] = float("-inf")
        rows.append(row)
    return pd.DataFrame(rows).sort_values("score", ascending=False).reset_index(drop=True)


if __name__ == "__main__":
    pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 90)
    stage = sys.argv[1] if len(sys.argv) > 1 else "s1"
    slots = tuple(int(x) for x in sys.argv[2].split(",")) if len(sys.argv) > 2 else (1, 2, 3, 4)
    fix = None
    if len(sys.argv) > 3 and sys.argv[3] == "vendor-minutes":
        fix = {k: {f"EntryMinute{k}": m} for k, m in VENDOR_MINUTE.items()}
    d = load(stage=stage, slots=slots, fix=fix)
    t = combine(d)
    print(t.drop(columns="_pick").head(12).round(2).to_string())
    for k, dd in d.items():
        for r in dd:
            x = dd[r]["net"]
            print(f"slot {k} {r}: sets positive {float((x.sum(1) > 0).mean()):.0%}, median Sharpe {float(np.median(sel.sharpe(x))):.2f}, best {float(sel.sharpe(x).max()):.2f}")
