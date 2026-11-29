"""The selection of a stage repeated with orders of N contracts on each instrument (the cost model charges what the
size adds), with a candidate chosen at one contract as the baseline: where does that candidate rank when the
selection is made for size, and is the size-N choice better than it beyond noise?

python3 capsel2.py <bot> <stage> <candidate> <N> ...     writes opt/reports/<bot>_<stage>_size<N>.json/.txt and
                                                         opt/reports/size_selection/<bot>_<candidate>.json"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import nbfinal  # noqa: E402
import sel      # noqa: E402
import study    # noqa: E402

if __name__ == "__main__":
    bot, stage, cand = sys.argv[1], sys.argv[2], sys.argv[3]
    o1 = nbfinal.stage_study(bot, stage)
    full = nbfinal.load(bot)[cand]["NQ"]
    base = {k: full[k] for k in o1["vary"]}
    out = {"bot": bot, "stage": stage, "candidate": cand, "candidate_settings": base, "n_sets": o1["n_sets"], "sizes": {}}
    os.makedirs(f"{sel.S}/opt/reports/size_selection", exist_ok=True)
    for n in map(int, sys.argv[4:]):
        o = nbfinal.stage_study(bot, stage, size={"NQ": n, "ES": n}, baseline=base)
        d = {k: v for k, v in o.items() if not k.startswith("_")}
        json.dump(d, open(f"{sel.S}/opt/reports/{bot}_{stage}_size{n}_{cand}.json", "w"), indent=1, default=str)
        open(f"{sel.S}/opt/reports/{bot}_{stage}_size{n}_{cand}.txt", "w").write(study.text(o) + "\n")
        r = {"best": int(o["best"]), "best_settings": o["best_settings"], "score_best": o["score"], "enough": o["enough"],
             "baseline": o.get("baseline"), "score_candidate": o.get("baseline_score"), "rank_candidate": o.get("baseline_rank"),
             "differs": {k: [base[k], o["best_settings"][k]] for k in base if float(base[k]) != float(o["best_settings"][k])} if not any(isinstance(v, (str, bool)) for v in base.values()) else None,
             "per": {}}
        for root in o["roots"]:
            p = o["per"][root]
            r["per"][root] = {"best": {k: p["best"].get(k) for k in ("sharpe", "usd_per_day", "per_trade", "trades")},
                              "candidate": {k: p.get("baseline", {}).get(k) for k in ("sharpe", "usd_per_day", "per_trade", "trades")},
                              "boot": p.get("boot_vs_baseline"), "sets_positive": p["sets_positive"]}
        out["sizes"][str(n)] = r
        json.dump(out, open(f"{sel.S}/opt/reports/size_selection/{bot}_{cand}.json", "w"), indent=1, default=str)
        print(f"{bot} {stage} {cand} size {n}: best #{r['best']} score {r['score_best']:.3f}; candidate #{r['baseline']} score {r['score_candidate']} rank {r['rank_candidate']} of {o['n_sets']}; differs {r['differs']}", flush=True)
        for root in o["roots"]:
            print("    ", root, r["per"][root], flush=True)
