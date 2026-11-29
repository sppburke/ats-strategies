"""Single-instrument selection: the same rule as the joint study, applied to one instrument's grid alone.
Used to answer 'is there a setting of this strategy that works on ES (or NQ) by itself?' honestly: the choice, its
walk-forward on that instrument, the deflated Sharpe and the overfitting check, next to the joint choice.

single(bot, stage, root) -> study dict (cached on disk); line(o, root) -> one text line."""
import json
import os
import pickle
import sys

sys.path.insert(0, os.path.dirname(__file__))
import nbfinal  # noqa: E402
import sel      # noqa: E402
import study    # noqa: E402


def single(bot, stage, root, slip="sel"):
    nq, es = nbfinal.STAGES[bot][stage]
    ids = nq if root == "NQ" else es
    disk = f"{nbfinal.OUT}/cache/{bot}_{stage}_{root}only.pkl"
    newest = max(os.path.getmtime(f"{sel.RUNS}/{i}/iterations.csv") for i in ids)
    if os.path.exists(disk) and os.path.getmtime(disk) > newest:
        return pickle.load(open(disk, "rb"))
    prior = 0
    for st, (a, b) in nbfinal.STAGES[bot].items():
        if st == stage:
            break
        prev = a if root == "NQ" else b
        if nbfinal.have(prev):
            prior += sel.load(prev, quiet=True).n
    o = study.study({root: sel.load(ids, quiet=True)}, slip=slip, label=f"{bot}_{stage}_{root}only", verbose=False, prior_trials=prior)
    os.makedirs(os.path.dirname(disk), exist_ok=True)
    pickle.dump(o, open(disk, "wb"))
    with open(f"{sel.S}/opt/reports/{bot}_{stage}_{root}only.txt", "w") as fh:
        fh.write(study.text(o) + "\n")
    with open(f"{sel.S}/opt/reports/{bot}_{stage}_{root}only.json", "w") as fh:
        json.dump({k: v for k, v in o.items() if not k.startswith("_")}, fh, indent=1, default=str)
    return o


def line(o, root):
    d = o["per"][root]
    b, w, q, p = d["best"], d["wf_own"], d["deflated"], o.get("pbo", {})
    wf = f"wf {w['sharpe_norm']:.2f} ({w['boot']['s5']:.2f}/{w['boot']['s50']:.2f}/{w['boot']['s95']:.2f})" if "error" not in w else "wf n/a"
    return (f"{o['label']:26s} #{o['best']:<5d} Sharpe {b['sharpe']:.2f} (norm {b['sharpe_norm']:.2f}, recent {b['recent_sharpe']:.2f}) ${b['usd_per_day']:.0f}/day "
            f"trades {b['trades']} {b['per_trade']:.1f} t/trade; sets positive {d['sets_positive']:.0%}; {wf}; deflated {q['dsr_all_trials']:.2f}/{q['trials']}; "
            f"PBO {p.get('pbo', float('nan')):.2f}; {study._f(o['best_settings'])}")


if __name__ == "__main__":
    bot, stage = sys.argv[1], sys.argv[2]
    for root in (sys.argv[3:] or ["ES", "NQ"]):
        print(line(single(bot, stage, root), root))
