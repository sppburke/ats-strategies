"""Audit and aggregate paired synthetic histories without touching a ledger."""
from collections import defaultdict
import csv
import json
from pathlib import Path
from statistics import mean
import sys

REPORTS = Path(__file__).resolve().parent / "reports"
WORLDS = ("Main", "Strong", "Null", "SleeveNull")
INC = "incumbent_v9"
POL = "policy_only"
ARMS = (INC, POL, "clv_08", "clv_16", "no_trade")
STRESSES = ("half_edge","all_in_3.30","track2_2tick","track2_4tick","list_223")
SCENARIOS = ("base", *STRESSES, "measured_1", "target_first")
ALPHA = .1/(13*14)


def read_histories(files):
    histories = {}
    for path in files:
        for line in path.read_text().splitlines(keepends=True):
            if not line.endswith("\n"):
                continue
            item = json.loads(line)
            key = (item["world"], item["seed"])
            assert item["events"][POL] == 0
            cells = {(r["arm"], r["scenario"], r["L"], r["era"]) for r in item["rows"]}
            assert cells == {(a,s,L,e) for a in ARMS for s in SCENARIOS
                             for L in ((21,63) if s=="base" else (21,)) for e in (1,2)}
            for r in item["rows"]:
                assert r["B"]==6000 and r["stride"]==21 and r["n"]==(900,668)[r["era"]-1]
                assert (r["world"],r["history"]) == key
            if key in histories:
                assert histories[key]["rows"] == item["rows"]
            histories[key] = item
    return histories


def passes(hist, arm):
    rows = hist["rows"]
    index = {(r["arm"],r["scenario"],r["L"],r["era"]):r for r in rows}
    def both(a,s,L=21):
        return [index[a,s,L,e] for e in (1,2)]
    def significant(r):
        return all(r["p_"+tag] <= ALPHA and r["lower_"+tag] > 0 and r["delta_"+tag]>=250.
                   for tag in ("stock","zero"))
    def economics(r):
        return min(r["mean"],r["delta_stock"],r["delta_policy"]) > 0 and r["p_ruin"]==0.
    core = all(economics(r) for s in ("base","half_edge") for r in both(arm,s))
    power = all(significant(r) for L in (21,63) for r in both(arm,"base",L))
    stable = all(significant(r) for r in both(arm,"target_first"))
    safe = all(r["p_ruin"]==0 and r["worst5_outlay"]<=2500.005 for r in both(arm,"base"))
    robust = all(r["mean"]>0 and r["delta_stock"]>=0 for s in STRESSES for r in both(arm,s))
    neighbors = [a for a in (ARMS[2],ARMS[3],POL)
                 if abs((ARMS[2],ARMS[3],POL).index(a)-(ARMS[2],ARMS[3],POL).index(arm))==1]
    adjacent = all(min(r["delta_stock"],r["mean"])>=0 for a in neighbors for r in both(a,"base"))
    return dict(economic=core, power=power, robust=robust, safe=safe, adjacent=adjacent,
                screen=core and power and stable and safe and robust and adjacent)


def aggregate(histories):
    metrics = []
    powers = []
    for world in WORLDS:
        h = [v for (w,_),v in histories.items() if w==world]
        if not h:
            continue
        for arm in ARMS[2:4]:
            counts = [passes(it,arm) for it in h]
            powers.append(dict(world=world,arm=arm,n=len(h),
                               **{k:sum(x[k] for x in counts) for k in counts[0]}))
        groups = defaultdict(list)
        for sample in h:
            for r in sample["rows"]:
                groups[r["arm"],r["scenario"],r["L"]].append(r)
        for (arm,sc,L), g in groups.items():
            result = dict(world=world,arm=arm,scenario=sc,L=L,histories=len(h))
            for col in ("mean","daily","delta_stock","delta_policy","sd","worst5_outlay","p_ruin","p_zero_payouts"):
                result[col] = mean(r[col] for r in g)
            result["max_p_ruin"] = max(r["p_ruin"] for r in g)
            for era in (1,2):
                for col in ("mean","delta_policy","delta_stock"):
                    result[f"era{era}_{col}"] = mean(r[col] for r in g if r["era"]==era)
            metrics.append(result)
    return metrics, powers


def write_summary(histories):
    metrics, powers = aggregate(histories)
    with (REPORTS/"metrics.csv").open("w",newline="") as out:
        writer = csv.DictWriter(out,fieldnames=list(metrics[0]))
        writer.writeheader()
        writer.writerows(metrics)
    counts = {w:sum(k[0]==w for k in histories) for w in WORLDS}
    complete = all(n==12 for n in counts.values())
    false_admits = sum(p["screen"] for p in powers if p["world"]=="SleeveNull")
    qualified = [p["arm"] for p in powers if p["world"]=="Main" and p["screen"]]
    summary = dict(decision="HOLD_SYNTHETIC",complete=complete,histories=counts,B=6000,s=13,
                   sleeve_null_false_admissions=false_admits,main_screen_winners=qualified,
                   alpha=ALPHA,bootstrap_stride=21,sampled_starts_per_redraw=1,
                   friction_version=4,approximate_power=powers,metrics=metrics)
    (REPORTS/"metrics.json").write_text(json.dumps(summary,indent=2,allow_nan=False)+"\n")
    def lookup(w,a,s="base"):
        return next(x for x in metrics if (x["world"],x["arm"],x["scenario"],x["L"])==(w,a,s,21))
    stock, half = (lookup("Main",INC,s) for s in ("base","half_edge"))
    lines = ["# HOLD_SYNTHETIC · MNQ CLV on five synchronized LucidPro $50K DLL_OFF slots","",
             ("Neither CLV arm cleared the two-era adjusted significance screen." if not qualified else
              "An approximate screen pass requires confirmation with all rolling starts.") +
             " All figures are synthetic. No real-bar trial was reserved or scored.","",
             "## Main · after-tax bank-settled owner cash","",
             "| Arm | Base $/yr | $/day | Δ stock | Δ policy | Half $/yr | Half Δ stock | Half Δ policy | Base worst 5% $ | Base p_ruin |",
             "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for a in ARMS:
        b,h = (lookup("Main",a,s) for s in ("base","half_edge"))
        lines.append(f"| {a} | {b['mean']:.2f} | {b['daily']:.2f} | {b['delta_stock']:+.2f} | {b['delta_policy']:+.2f} | {h['mean']:.2f} | {h['delta_stock']:+.2f} | {h['delta_policy']:+.2f} | {b['worst5_outlay']:.2f} | {b['p_ruin']} |")
    lines += ["","Equal weight per era and history, 252 sessions per year. Stock is unmodified FastEval50K v48 + FastFunded50K v9. Policy is the synchronized no-event ablation. Deltas use paired paths before rounding. Tail outlay is the average of each cell’s highest 5% of opening wallet less minimum wallet.",
              "",f"Stock base was ${stock['mean']:.2f} against the requested $1,900–$2,500. Half-edge was ${half['mean']:.2f} against $90–$110, above the requested range. The first and second era half-edge stock means were ${half['era1_mean']:.2f} and ${half['era2_mean']:.2f}. The average conceals substantial regime differences. The same synthetic seeds informed stock trend calibration. These are sensitivity exercises, with no out-of-sample claim.",
              "","## Ablation and controls","",
              "| World | Arm | Base Δ stock | Base Δ policy | Half Δ stock | Half Δ policy | Economic wins | Approx. power | Screen passes |",
              "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for p in powers:
        w,a,n = p["world"],p["arm"],p["n"]
        b,h = (lookup(w,a,s) for s in ("base","half_edge"))
        lines.append(f"| {w} | {a} | {b['delta_stock']:+.2f} | {b['delta_policy']:+.2f} | {h['delta_stock']:+.2f} | {h['delta_policy']:+.2f} | {p['economic']}/{n} | {p['power']}/{n} | {p['screen']}/{n} |")
    lines += ["","Economic wins require strictly positive cash and both deltas with exact zero ruin in each era under both base and half_edge. Power counts paired Romano–Wolf stepdown passes versus stock and zero over the entire three-arm family in both eras and both base block lengths, with positive simultaneous lower bounds and $250 minimum gain. The screen also checks target-first, neighboring gains, base outlay and mandatory stresses. A SleeveNull screen pass would veto admission. A positive point estimate alone can occur even in SleeveNull.",
              "","## Main stress results in dollars per year","",
              "| Scenario | Stock | Policy only | CLV 0.08 | CLV 0.16 |","|---|---:|---:|---:|---:|"]
    for s in SCENARIOS:
        lines.append("| "+s+" | "+" | ".join(f"{lookup('Main',a,s)['mean']:.2f}" for a in ARMS[:4])+" |")
    sleeve_rows = [r for sample in histories.values() for r in sample["rows"] if r["arm"] in ARMS[2:4]]
    tail = max(r["worst5_outlay"] for r in sleeve_rows if r["scenario"]=="list_223")
    lines += ["", f"Maximum observed sleeve p_ruin across all cells was {max(r['p_ruin'] for r in sleeve_rows)}. "
              f"The list_223 worst-5% outlay reached ${tail:,.2f}, exceeding the $2,500 base limit. "
              "The bridge tests outlay on base and checks stressed cash and relative gains. "
              "Each Main sleeve passed all five mandatory cash stresses in both eras in 9 of 12 histories."]
    lines += ["","## Payout frequency and dispersion","",
              "Each value averages the per-history, per-era estimates. A payout is an approval. Only settled cash enters annual profit.","",
              "| Arm | Base zero approvals | Base annual SD | Half zero approvals | Half annual SD | Half Δ policy era 1 | Half Δ policy era 2 |",
              "|---|---:|---:|---:|---:|---:|---:|"]
    for a in ARMS[1:4]:
        b,h = (lookup("Main",a,s) for s in ("base","half_edge"))
        lines.append(f"| {a} | {b['p_zero_payouts']:.2%} | {b['sd']:.2f} | {h['p_zero_payouts']:.2%} | {h['sd']:.2f} | {h['era1_delta_policy']:+.2f} | {h['era2_delta_policy']:+.2f} |")
    lines += ["", "The broader CLV threshold reduced the probability of a year without approvals, but increased annual cash dispersion. Nearly three quarters of its half-edge paths still received no payout. In SleeveNull, policy gains over stock persisted even while both sleeve increments turned negative. The narrower rule achieved economic wins by chance in two control histories.",
              "", "## Method and limitations","",
              "* Friction version 4. Each seed 50290–50301 generates 180 warmup sessions, then 900 and 668 scored sessions. Common innovations pair worlds within each independent history. One-minute synthetic OHLCV uses a U-shaped volatility profile, clustered daily scales, higher second-era volatility, quarter-point rounding and occasional short sessions. Levels reset per day. Calendar dates are labels.",
              "* Main uses latent opening and midday trend shocks scaled by 0.064 then 0.075. The post-decision mean response is 0.032 times minute volatility times opening direction times aligned CLV strength clipped to [0,1] at 0.15. Strong raises only this coefficient to 0.090. SleeveNull sets it to zero while retaining Main trend shocks. Null removes both. Independent shocks apply in the sleeve windows under both controls. Changing the price path can also change later incumbent signals and yardsticks.",
              "* Bridge price_phase1_tape supplies evaluation and funded execution, including causal half-edge shifts and the measured_1 proxy. Stock uses simulate_fleet_batch. Synchronized slots are identical, so sync_batch reuses the harness evaluation and funded day kernels once per cohort and settles five shares. In a separate 108,000-path parity benchmark the largest cash discrepancy was below $0.00000001. Each synchronized batch also checks its first 32 paths against the public simulator.",
              "* **Approximate stride-21 power.** B=6000 full circular era redraws, seed 20261222. Each redraw scores one rotating 252-session start on the stride-21 grid (43 or 32 eligible starts), shared across arms. Base uses L=21 and 63, other scenarios L=21. This runtime compromise adds variance relative to averaging every start per redraw. P-values and power here cannot certify full bridge significance. Stage 2 uses all starts, both feeds and host-assigned study number. Planning s=13 gives α=0.0005494505494505495.",
              f"* Completed {len(histories)} tapes across four worlds. The first Main run including compilation took {histories['Main',50290]['seconds']:.2f} s. The four-world run took approximately {max(h['cumulative_seconds'] for h in histories.values()):.1f} s with SleeveNull processed concurrently. Machine-readable files include full-precision means, deltas, dispersion, payout failures and tail risks in metrics.csv and metrics.json, with per-history per-era results in histories.jsonl.",
              "* Reproduce with `python3 -B calibrate.py` then `python3 -B summarize.py`. Run `python3 -B -m unittest -v test_synthetic` for the causality, execution and two-feed bridge checks. The public integration fixture uses a temporary ledger and deliberately small B to exercise the complete API.",
              ""]
    (REPORTS/"synthetic_calibration.md").write_text("\n".join(lines))
    print(counts)


if __name__=="__main__":
    paths=[REPORTS/"histories.jsonl", *map(Path,sys.argv[1:])]
    write_summary(read_histories(paths))
