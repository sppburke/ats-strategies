"""Report exact contrasts and observed history pass fractions from the synthetic experiment."""

from pathlib import Path
import numpy as np
import pandas as pd
from strategy import GRID_LAYOUT
from harness import lucid_bridge as lb
from harness.registry import alpha_for_study
from run_study import DELTA_MIN, MAX_OUTLAY, OUTLAY_BUDGET, MAX_RUIN_PROB

REPORT = Path("reports")
INC = "incumbent_v9"
POL = "policy_only"
ALPHA = alpha_for_study(13)
ARMS = [INC, *GRID_LAYOUT]
WORLDS = ["Main", "Strong", "Null", "SleeveNull"]


def decisions(data):
    results = []
    for (world, seed), df in data.groupby(["world", "history"]):
        cells = {}
        for (sc, era, L), g in df.groupby(["scenario", "era", "L"]):
            cell = {}
            for row in g.to_dict(orient="records"):
                for key in ("inc", "zero"):
                    row["delta_vs_" + key] = row["delta_" + key]
                    row["adj_lower_vs_" + key] = row["lower_" + key]
                    row["ci90_vs_" + key] = [None, row["upper_" + key]]
                    row["p_adj_vs_" + key] = row["p_" + key]
                cell[row["arm"]] = row
            cell["no_trade"] = dict(mean=0.0, worst5_outlay=0.0, p_ruin=0.0)
            cells["primary", sc, era, L] = cell
        _, verdicts = lb._study_verdicts(
            cells,
            GRID_LAYOUT,
            np.array(GRID_LAYOUT),
            (1, 2),
            (21, 63),
            lb.MANDATORY_STRESSES,
            ALPHA,
            DELTA_MIN,
            MAX_RUIN_PROB,
            MAX_OUTLAY,
            OUTLAY_BUDGET,
            True,
            INC,
            require_secondary=False,
        )
        for a, (verdict, reasons) in verdicts.items():
            both = df[(df.arm == a) & df.scenario.isin(["base", "half_edge"])]
            positive = bool((both[["delta_inc", "mean"]] > 0).all().all())
            incremental = bool((both.delta_policy > 0).all())
            safe = bool((df[df.arm == a].p_ruin == 0.0).all())
            change = verdict.startswith("CHANGE")
            results.append(
                dict(
                    world=world,
                    history=seed,
                    arm=a,
                    bridge_proxy=change,
                    both_positive=positive,
                    above_policy=incremental,
                    zero_ruin=safe,
                    sleeve_pass=change and safe and positive and incremental and a != POL,
                    reasons=" | ".join(reasons),
                )
            )
    return pd.DataFrame(results)


def main():
    df = pd.read_csv(REPORT / "metrics.csv", float_precision="round_trip")
    counts = df.groupby("history").size()
    good = counts[counts == 360].index
    df = df[df.history.isin(good)]
    n = len(good)
    assert n and set(df.B) == {6000} and set(df.stride) == {21}
    assert not df.duplicated(["history", "world", "era", "L", "scenario", "arm"]).any()
    assert len(df) and df.notna().all().all()
    verdicts = decisions(df)
    verdicts.to_csv(REPORT / "decisions.csv", index=False)
    groups = ["world", "scenario", "L", "arm"]
    summary = df.groupby(groups).agg(
        annual=("mean", "mean"),
        day=("day", "mean"),
        vs_stock=("delta_inc", "mean"),
        vs_policy=("delta_policy", "mean"),
        worst5_outlay=("worst5_outlay", "mean"),
        p_ruin=("p_ruin", "max"),
        annual_sd=("sd", "mean"),
        p_zero=("zero_payout", "mean"),
        events=("events", "sum"),
        gross=("gross_points", "sum"),
    )
    summary.to_csv(REPORT / "scenario_means.csv")
    power = verdicts.groupby(["world", "arm"])[
        ["bridge_proxy", "both_positive", "above_policy", "sleeve_pass"]
    ].sum()
    power.to_csv(REPORT / "power.csv")
    lines = [
        "# HOLD_SYNTHETIC · MNQ IB60",
        "",
        f"{n} complete independent paired histories. Annual figures are equal-weight means across histories and both eras. "
        "Each cell is after tax and bank settlement across five slots, with 252 sessions per year. "
        "Outlay averages each cell’s mean of the largest 5% of wallet draws. Ruin is the maximum unrounded frequency in the displayed scenario.",
        "",
        "The screen samples one of 43 or 32 stride-21 starts per redraw. Full-stride power is unresolved. "
        "A zero pass count here cannot rule out a small sleeve effect. No host reservation, real bars or holdout were used.",
        "",
        "## Main · 21-session blocks",
        "",
        "| Arm | $/yr | $/day | Δ stock | Δ policy | Half $/yr | Half Δ stock | Half Δ policy | Outlay | Ruin | Screen passes |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for a in ARMS:
        x = summary.loc["Main", "base", 21, a]
        h = summary.loc["Main", "half_edge", 21, a]
        count = "—" if a in (INC, POL) else str(power.loc[("Main", a), "sleeve_pass"]) + "/" + str(n)
        lines.append(
            f"| {a} | {x.annual:.2f} | {x.day:.4f} | {x.vs_stock:.2f} | {x.vs_policy:.2f} | {h.annual:.2f} | {h.vs_stock:.2f} | {h.vs_policy:.2f} | {x.worst5_outlay:.2f} | {x.p_ruin!s} | {count} |"
        )
    lines.extend(
        [
            "",
            "No trade has zero cash, outlay and ruin. The stock target is $1,900–$2,500 base and $90–$110 half-edge.",
            "",
            "## World checks",
            "",
            "| World | Arm | Base | Δ policy | Half | Half Δ policy | Positive vs policy in both | Joint passes |",
            "|---|---|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for world in WORLDS:
        for a in GRID_LAYOUT:
            x = summary.loc[world, "base", 21, a]
            h = summary.loc[world, "half_edge", 21, a]
            p = power.loc[world, a]
            lines.append(
                f"| {world} | {a} | {x.annual:.2f} | {x.vs_policy:.2f} | {h.annual:.2f} | {h.vs_policy:.2f} | {int(p.above_policy)}/{n} | {int(p.sleeve_pass)}/{n} |"
            )
    lines.extend(
        [
            "",
            "## Main stress means in dollars per fleet year",
            "",
            "| Scenario | v48/v9 | Policy | Q40 | NR4 | NR7 |",
            "|---|---:|---:|---:|---:|---:|",
        ]
    )
    for sc in ["base", *lb.MANDATORY_STRESSES, "measured_1", "target_first"]:
        lines.append(
            "| "
            + sc
            + " | "
            + " | ".join(f"{summary.loc[('Main', sc, 21, a), 'annual']:.2f}" for a in ARMS)
            + " |"
        )
    stock = summary.loc["Main", "base", 21, INC]
    half = summary.loc["Main", "half_edge", 21, INC]
    lines.extend(
        [
            "",
            "## Calibration and attribution",
            "",
            f"Stock averaged ${stock.annual:,.2f} base and ${half.annual:,.2f} under half-edge. "
            + (
                "Both means meet the calibration targets."
                if 1900 <= stock.annual <= 2500 and 90 <= half.annual <= 110
                else "The stock calibration misses at least one target. The cash levels are illustrative."
            ),
            "",
            "No-trade cash is zero under every pricing assumption. The tables below separate the policy comparison from the screen’s significance requirement.",
            "",
            "| World | Arm | Trades per 252 | Points per trade | SD of yearly cash | No payouts |",
            "|---|---|---:|---:|---:|---:|",
        ]
    )
    for world in WORLDS:
        for a in GRID_LAYOUT:
            x = summary.loc[world, "base", 21, a]
            trades = x.events * 252 / (n * 1568)
            points = f"{x.gross / x.events:.3f}" if x.events else "—"
            lines.append(
                f"| {world} | {a} | {trades:.2f} | {points} | {x.annual_sd:.2f} | {x.p_zero:.2%} |"
            )
    lines.extend(
        [
            "",
            "Trade counts are generic events only. Gross points describe one micro before account limits. Cash SD and no-payout rates are averages of the individual history and era statistics.",
            "",
            Path("method.md").read_text(),
        ]
    )
    (REPORT / "synthetic_calibration.md").write_text("\n".join(lines))
    print("\n".join(lines[:16]))


if __name__ == "__main__":
    main()
