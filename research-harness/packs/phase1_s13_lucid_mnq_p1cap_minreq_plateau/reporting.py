"""Summarize complete or interrupted Stage 1 synthetic histories."""

from collections import Counter
import csv
import json
from math import isfinite
from statistics import fmean

import run_study as rs
from harness import stats

EXPECTED = {"Main": 7, "Strong": 3, "Null": 2}
INC = "incumbent_v9"
ARMS = (INC, *rs.GRID)
BASES = ("inc", "zero")
COORDS = {arm: (i, j) for i, row in enumerate(rs.LAYOUT) for j, arm in enumerate(row)}
MEANS = ("mean", "mean_per_day", "delta_vs_inc", "half_edge", "half_delta_vs_inc")
MAXIMA = ("base_worst5_outlay", "max_worst5_outlay", "max_p_ruin")
CHECKS = ("bridge_change", "exact_zero", "adjacent_inc", "adjacent_zero", "full_pass")


def _history(record):
    """Rebuild the bridge's two worst-era grids for each history independently."""
    rows = record["rows"]
    scored = [r for r in rows if r["series"] == "primary" and r["L"] == rs.BLOCKS[0]]
    base = [r for r in scored if r["scenario"] == "base"]
    grids = {
        key: [
            [min(r[f"delta_vs_{key}"] for r in base if r["arm"] == arm) for arm in row]
            for row in rs.LAYOUT
        ]
        for key in BASES
    }
    arms = {}
    for arm in ARMS:
        all_rows = [r for r in rows if r["arm"] == arm]
        worlds = {}
        for name in dict.fromkeys(r["scenario"] for r in scored):
            cells = [r for r in scored if r["arm"] == arm and r["scenario"] == name]
            worlds[name] = {
                field: fmean(r[field] for r in cells)
                for field in ("mean", "mean_per_day", "delta_vs_inc")
            }
        row = {
            **worlds["base"],
            "half_edge": worlds["half_edge"]["mean"],
            "half_delta_vs_inc": worlds["half_edge"]["delta_vs_inc"],
            "base_worst5_outlay": max(
                r["worst5_outlay"] for r in base if r["arm"] == arm
            ),
            "max_worst5_outlay": max(r["worst5_outlay"] for r in all_rows),
            "max_p_ruin": max(r["p_ruin"] for r in all_rows),
            "worlds": worlds,
        }
        if arm in rs.GRID:
            row["verdict"] = record["verdicts"][arm]["verdict"]
            row["bridge_change"] = row["verdict"].startswith("CHANGE")
            row["exact_zero"] = bool(record["exact_zero_ruin"][arm]) and all(
                r["p_ruin"] == 0.0 for r in all_rows
            )
            for key, grid in grids.items():
                row[f"adjacent_{key}"] = stats.adjacent_grid_check(grid, COORDS[arm])
            row["full_pass"] = all(row[key] for key in CHECKS[:-1])
        arms[arm] = row
    return {
        **{k: record[k] for k in ("group", "seed", "trend", "starts_per_era")},
        "arms": arms,
        "worst_era_grids": grids,
        "full_pass_count": sum(arms[arm]["full_pass"] for arm in rs.GRID),
    }


def _aggregate(histories):
    groups = {}
    for group in EXPECTED:
        subset = [h for h in histories if h["group"] == group]
        if not subset:
            continue
        groups[group] = {}
        for arm in ARMS:
            rows = [h["arms"][arm] for h in subset]
            metrics = {key: fmean(r[key] for r in rows) for key in MEANS}
            metrics.update({key: max(r[key] for r in rows) for key in MAXIMA})
            metrics["n"] = len(rows)
            if arm in rs.GRID:
                metrics.update({key: sum(r[key] for r in rows) for key in CHECKS})
                metrics["full_pass_rate"] = metrics["full_pass"] / len(rows)
            metrics["worlds"] = {
                name: {
                    key: fmean(r["worlds"][name][key] for r in rows)
                    for key in ("mean", "delta_vs_inc")
                }
                for name in rows[0]["worlds"]
            }
            groups[group][arm] = metrics
    return groups


def _decision(histories, groups):
    reasons = []
    counts = Counter(h["group"] for h in histories)
    if counts != EXPECTED:
        reasons.append(f"Partial or unexpected sample ({dict(counts)}).")
    complete_sampling = all(h["starts_per_era"] == [43, 32] for h in histories)
    if not complete_sampling:
        reasons.append(
            "The three-start screen cannot establish a full stride-21 admission rate for the 12 histories."
        )
    main = groups.get("Main", {})
    if not main or not 4700 <= main[INC]["mean"] <= 5300:
        reasons.append("Main incumbent mean is missing or outside $4,700–$5,300.")
    ranking = sorted(rs.GRID, key=lambda a: -main[a]["mean"]) if main else []
    eligible = [
        a
        for a in ranking
        if counts == EXPECTED
        and complete_sampling
        and all(h["arms"][a]["exact_zero"] for h in histories)
        and groups["Main"][a]["full_pass"] >= 4
        and groups["Strong"][a]["full_pass"] >= 2
        and groups["Null"][a]["full_pass"] == 0
    ]
    if counts == EXPECTED and complete_sampling and not eligible:
        reasons.append("No single arm satisfied the review criteria.")
    winner = eligible[0] if eligible and not reasons else None
    return {
        "decision": "ADMIT_STAGE2" if winner else "HOLD_SYNTHETIC",
        "winner": winner,
        "reasons": reasons,
        "counts": dict(counts),
        "main_ranking": ranking,
        "pass_count_qualifiers": eligible,
    }


def _paired(histories):
    (a, b), (c, d) = rs.LAYOUT
    contrasts = {
        "Raise minimum, cap off": (b, a),
        "Raise minimum, cap $1,500": (d, c),
        "Enable cap, minimum $1,500": (c, a),
        "Enable cap, minimum $2,000": (d, b),
    }
    pairs = []
    for h in histories:
        if h["group"] == "Main":
            arms = h["arms"]
            pairs.append(
                {
                    "seed": h["seed"],
                    **{
                        label: {
                            key: arms[after][key] - arms[before][key]
                            for key in ("mean", "half_edge")
                        }
                        for label, (after, before) in contrasts.items()
                    },
                }
            )
    if pairs:
        pairs.append(
            {
                "seed": "Main mean",
                **{
                    label: {
                        key: fmean(p[label][key] for p in pairs)
                        for key in ("mean", "half_edge")
                    }
                    for label in contrasts
                },
            }
        )
    return pairs


def _takeaways(summary):
    if summary["counts"] != EXPECTED:
        return []
    main = summary["groups"]["Main"]
    a, b = rs.LAYOUT[1]
    c, d = rs.LAYOUT[0]
    screen = " screen" if summary["screen"] else ""
    diffs = [
        h["arms"][b]["mean"] - h["arms"][a]["mean"]
        for h in summary["histories"]
        if h["group"] == "Main"
    ]
    return [
        f"## What changed in the Main{screen}",
        "",
        f"The incumbent averaged ${main[INC]['mean']:,.2f} per year. "
        f"Enabling the $1,500 P1 cap changed annual base cash by "
        f"${main[a]['mean'] - main[c]['mean']:+,.2f} at the $1,500 minimum "
        f"and ${main[b]['mean'] - main[d]['mean']:+,.2f} at the $2,000 minimum. "
        f"The corresponding half-edge changes were ${main[a]['half_edge'] - main[c]['half_edge']:+,.2f} "
        f"and ${main[b]['half_edge'] - main[d]['half_edge']:+,.2f}.",
        "",
        f"With P1 capped, increasing the request minimum changed base cash by "
        f"${main[b]['mean'] - main[a]['mean']:+,.2f} a year and helped in "
        f"{sum(x > 0 for x in diffs)}/{len(diffs)} histories. Under half edge it changed cash by "
        f"${main[b]['half_edge'] - main[a]['half_edge']:+,.2f}. Both minimums permit repeat "
        "requests below $2,500. This grid cannot identify the effect of waiting for the full $2,500. "
        "The arm-to-arm differences are descriptive. The adjusted tests compare each arm to the two baselines.",
        "",
    ]


def _markdown(summary):
    groups = summary["groups"]
    histories = summary["histories"]
    lines = [
        "# Stage 1 synthetic calibration",
        "",
        f"**{summary['decision']}**",
        "",
        *summary["reasons"],
        "",
        f"Processed {len(histories)} of 12 planned histories. Calibration wall time was {summary['seconds']:.1f} seconds.",
        "",
        *_takeaways(summary),
        "## Method",
        "",
        summary["method"],
        "",
        f"The adapter matched the reference on {sum(r['reference_paths_checked'] for r in summary['records'] + summary['audits']):,} sampled path comparisons across completed runs. Each comparison covered owner cash, wallet low, ruin and payout count.",
        "",
        *_audit_markdown(summary),
        "## Review rule and screen results" if summary["screen"] else "## Review rule",
        "",
        "The study needs all starts for 7 Main, 3 Strong and 2 Null histories to estimate the requested admission rates. "
        "The Main calibration target is $4,700–$5,300. My proposed review convention for a complete panel "
        "is to rank by Main cash among arms passing a majority of Main and Strong histories, no Null histories, "
        "and the exact zero-ruin veto everywhere. The harness decides each history separately.",
        "",
        "A gate pass requires the bridge CHANGE verdict for that history, both adjacency "
        "checks and exactly zero observed ruin in every row for that arm, including diagnostics. "
        "The bridge includes both baselines, statistical, risk, stress, secondary and "
        "target-first checks. Zero observed ruin cannot prove a population risk bound.",
        "",
    ]
    if summary["main_ranking"]:
        focus = summary["winner"] or summary["main_ranking"][0]
        title = "Admitted arm" if summary["winner"] else "Descriptive Main leader"
        i, j = COORDS[focus]
        neighbors = (rs.LAYOUT[1 - i][j], rs.LAYOUT[i][1 - j])
        lines += [
            f"### {title} and its neighbors",
            "",
            f"`{focus}` has Main mean ${groups['Main'][focus]['mean']:,.2f}. "
            f"Its two single-axis neighbors are `{neighbors[0]}` and `{neighbors[1]}`. "
            "For each history, harness.stats.adjacent_grid_check requires both neighbors' "
            "worst-era primary base gains at block 21 to be nonnegative against each baseline.",
            "",
        ]
        for group, metrics in groups.items():
            count = sum(
                h["arms"][focus]["adjacent_inc"] and h["arms"][focus]["adjacent_zero"]
                for h in histories
                if h["group"] == group
            )
            lines.append(
                f"- {group} supports the local plateau in {count}/{metrics[focus]['n']} histories."
            )
    lines += [
        "",
        "## Fleet cash and risk",
        "",
        "Dollar means weight primary block-21 eras equally within each history and histories "
        "equally within each group. Cash is after-tax and bank-settled over 252 sessions. "
        "Each delta uses the incumbent in the same scenario. Base tail is the larger of the two primary block-21 era means of the largest 5% "
        "of outlays, then maximized across histories. All-cell maxima also include the second "
        "block, stresses, diagnostics and secondary feed. CSV and JSON retain unrounded metrics.",
        "",
        "| Group | Arm | Base | Per day | Δ base | Half edge | Δ half | Base tail | Max tail, all cells | Max p_ruin |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for group, metrics in groups.items():
        for arm, row in metrics.items():
            values = " | ".join(
                f"{row[k]:,.2f}"
                for k in (*MEANS, "base_worst5_outlay", "max_worst5_outlay")
            )
            lines.append(f"| {group} | {arm} | {values} | {row['max_p_ruin']!r} |")
    lines += [
        "",
        "## Diagnostic gate counts"
        if summary["screen"]
        else "## Fixed-arm admission counts",
        "",
        "| Group | Arm | Bridge CHANGE | Exact zero | Adj. vs incumbent | Adj. vs zero | Gate pass |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for group, metrics in groups.items():
        for arm in rs.GRID:
            row = metrics[arm]
            checks = " | ".join(f"{row[k]}/{row['n']}" for k in CHECKS)
            lines.append(f"| {group} | {arm} | {checks} |")
    lines += [
        "",
        "## Histories",
        "",
        "Each arm shows its bridge verdict and whether it passed all checks.",
        "",
        "| Group | Seed | Trend | " + " | ".join(rs.GRID) + " | Gate pass |",
        "|---|---:|---:|" + "---|" * len(rs.GRID) + "---:|",
    ]
    for h in histories:
        statuses = []
        for arm in rs.GRID:
            row = h["arms"][arm]
            status = "pass" if row["full_pass"] else "fail"
            statuses.append(f"{row['verdict'].split()[0]} / {status}")
        lines.append(
            f"| {h['group']} | {h['seed']} | {h['trend']} | "
            + " | ".join(statuses)
            + f" | {h['full_pass_count']}/{len(rs.GRID)} |"
        )
    if summary["main_contrasts"]:
        labels = [k for k in summary["main_contrasts"][0] if k != "seed"]
        lines += [
            "",
            "## Paired Main contrasts",
            "",
            "Cells show base / half-edge cash differences in dollars for a minimum increase "
            "from $1,500 to $2,000 or enabling the $1,500 cap. These are descriptive differences.",
            "",
            "| Seed | " + " | ".join(labels) + " |",
            "|---|" + "---:|" * len(labels),
        ]
        for pair in summary["main_contrasts"]:
            cells = [
                f"{pair[k]['mean']:+,.2f} / {pair[k]['half_edge']:+,.2f}"
                for k in labels
            ]
            lines.append(f"| {pair['seed']} | " + " | ".join(cells) + " |")
    lines += [
        "",
        "## Stress and diagnostic scenarios",
        "",
        "Each candidate cell shows mean cash / paired delta in dollars. Group means can "
        "hide failed eras. The history verdicts retain the bridge's individual tests.",
        "",
        "| Group | Scenario | Incumbent | " + " | ".join(rs.GRID) + " |",
        "|---|---|---:|" + "---:|" * len(rs.GRID),
    ]
    for group, metrics in groups.items():
        for name, base in metrics[INC]["worlds"].items():
            cells = []
            for arm in rs.GRID:
                w = metrics[arm]["worlds"][name]
                cells.append(f"{w['mean']:,.2f} / {w['delta_vs_inc']:+,.2f}")
            lines.append(
                f"| {group} | {name} | {base['mean']:,.2f} | "
                + " | ".join(cells)
                + " |"
            )
    return "\n".join(lines) + "\n"


def _json_values(value):
    """Represent undefined auxiliary diagnostics such as effective sample size as null."""
    if isinstance(value, dict):
        return {key: _json_values(v) for key, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_values(v) for v in value]
    if hasattr(value, "tolist"):
        return _json_values(value.tolist())
    if isinstance(value, float) and not isfinite(value):
        return None
    return value


def _audit_markdown(summary):
    if not summary["screen"]:
        return []
    audits = summary["audits"]
    lines = [
        "## Full stride-21 checks",
        "",
        f"Completed {len(audits)} of 12 histories using all 43 and 32 annual starts. "
        "The combined full-panel rate remains unknown. These checks are separate from the "
        "screen below. Each repeats a screen seed and adds no independent history.",
        "",
    ]
    if audits:
        lines.extend(
            [
                "| Group / seed | Arm | Base | Per day | Δ base | Half edge | Δ half | Base tail | Max tail | Max p_ruin | Both neighbor checks | Gate pass |",
                "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|",
            ]
        )
        for record in audits:
            h = _history(record)
            for arm, row in h["arms"].items():
                vals = " | ".join(f"{row[k]:,.2f}" for k in (*MEANS, *MAXIMA[:-1]))
                adj = row.get("adjacent_inc", "") and row["adjacent_zero"]
                lines.append(
                    f"| {h['group']} / {h['seed']} | {arm} | {vals} | {row['max_p_ruin']!r} | {adj} | {row.get('full_pass', '')} |"
                )
        lines += ["", "### Full checks by history", ""]
        for record in audits:
            lead = record["lead"]
            info = record["verdicts"][lead]
            result = info["verdict"].split()[0]
            passes = sum(
                a["full_pass"]
                for a in _history(record)["arms"].values()
                if "full_pass" in a
            )
            reasons = " · ".join(info["reasons"][:2]) or "all bridge tests passed"
            if len(info["reasons"]) > 2:
                reasons += ". All reasons appear in `metrics.json`"
            lines += [
                f"- {record['group']} {record['seed']} had {passes}/4 passing arms. Bridge lead `{lead}` returned `{result}` ({reasons})."
            ]
        lines += [""]
    lines += [
        "## Three-start screen",
        "",
        "All following tables use only the reduced screen. Its p-values, gate counts and cash estimates "
        "can change with full sampling. In particular, fewer starts can raise the variance of replicate means.",
        "",
    ]
    return lines


def write_report(records, seconds, method, audits=()):
    """Emit only the synthetic report and machine-readable calibration metrics."""
    histories = [_history(record) for record in records]
    groups = _aggregate(histories)
    if len({tuple(h["starts_per_era"]) for h in histories}) > 1:
        raise ValueError("Never pool different annual-start designs")
    if any(r["starts_per_era"] != [43, 32] for r in audits):
        raise ValueError("Audit requires all stride-21 starts")
    screen = any(h["starts_per_era"] != [43, 32] for h in histories)
    summary = {
        **_decision(histories, groups),
        "seconds": seconds,
        "method": method,
        "groups": groups,
        "histories": histories,
        "main_contrasts": _paired(histories),
        "layout": rs.LAYOUT,
        "records": records,
        "audits": list(audits),
        "screen": screen,
        "full_groups": _aggregate([_history(a) for a in audits]) if screen else groups,
        "index_bytes_dev": rs.INDEX_BYTES,
    }
    directory = rs.PACK / "reports"
    directory.mkdir(exist_ok=True)
    payload = json.dumps(_json_values(summary), indent=2, allow_nan=False)
    (directory / "metrics.json").write_text(payload + "\n", encoding="utf-8")
    fields = (
        "scope",
        "group",
        "seed",
        "trend",
        "arm",
        "n",
        *MEANS,
        *MAXIMA,
        "verdict",
        *CHECKS,
        "full_pass_rate",
    )
    with (directory / "metrics.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for group, metrics in groups.items():
            for arm, row in metrics.items():
                writer.writerow(
                    dict(
                        row,
                        scope="screen_group" if screen else "group",
                        group=group,
                        arm=arm,
                    )
                )
        for h in histories + [_history(a) for a in audits]:
            for arm, row in h["arms"].items():
                scope = (
                    "screen_history"
                    if h["starts_per_era"] == [3, 3]
                    else "full_history"
                )
                writer.writerow(
                    dict(
                        row,
                        scope=scope,
                        group=h["group"],
                        seed=h["seed"],
                        trend=h["trend"],
                        arm=arm,
                        n=1,
                    )
                )
    (directory / "synthetic_calibration.md").write_text(
        _markdown(summary), encoding="utf-8"
    )
    print(summary["decision"], summary["winner"] or "", flush=True)
    return summary
