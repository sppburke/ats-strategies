"""Write the delivery manifest and the compact score tables."""
from collections import Counter
import json

from audit import RUNS
from score import OUT, SELECTED

RISK = {
    "R0": "Raw daily trade sum",
    "R1": "Daily trade sum rounded to cents",
    "R2": "Lifetime currency sum minus date baseline",
    "R3": "Daily tick sum converted to currency",
    "R4": "Cents comparison with a daily halt",
    "R5": "Raw daily trade sum with a daily halt",
    "R6": "Lifetime gross profit plus loss minus date baseline",
    "R7": "Lifetime points difference converted to currency",
    "R8": "Lifetime gross calculation with a daily halt",
}
COLLISION = {
    "C0": "Round 1 G6 latch on old target reach",
    "C1": "No reversal latch",
    "C2": "Latch the new side only",
    "C3": "Old target strictly beyond the new stop",
    "C4": "Old target at or before the new stop",
    "C5": "Both old brackets reachable",
    "C6": "Virtual first extreme adverse to the old side",
    "C7": "Virtual first extreme favorable to the old side",
    "C8": "Old target at or beyond the new stop, or both old brackets reachable",
    "C9": "C8 with the competing old stop limited to the first virtual leg",
    "C10": "C8 plus the replay-only native target collision",
    "C11": "C10 with either old bracket sufficient after a native target",
}
FILLS = {
    "F0": "Standard replay with no nonpositive-price guard and open gap improvement",
    "F1": "Filter nonpositive protective prices",
    "F2": "Filter protective orders only when the entry was nonpositive",
    "F3": "Both nonpositive guards and limit-price execution on a one-tick gap",
}
DIAGNOSTICS = {
    "D0": "Supplied NG bars",
    "D1": "Omit the January 23 exchange session from the NG input",
    "D2": "Omit the January 23 calendar date from the NG input",
    "D3": "End the January 23 NG data before its first unmatched fill",
}
EXPECTED_NG = ("Three extra shorts on 2026-01-23 and one missing short on 2026-01-26 "
               "with the supplied bars. Predicted 5,870 versus 5,868 trades.")


def outcome_out(reading, data):
    stats = Counter()
    exact_runs = 0
    for run in data.values():
        counts = run.get("readings", {}).get(reading)
        if not counts:
            continue
        row = counts["conditional_oracle"]
        stats.update(row)
        exact_runs += row["extra"] == row["missed"] == 0
    return stats["extra"], stats["missed"], exact_runs


def fill_out():
    totals = {key: Counter() for key in FILLS}
    for line in (OUT / "verification.txt").read_text().splitlines():
        if line.startswith("  F"):
            key, _, detail = line.strip().partition(" ")
            values = json.loads(detail.replace("'", '"'))
            totals[key].update(values)
    return totals


def diag_out():
    scores = {}
    for line in (OUT / "ng_data.txt").read_text().splitlines():
        if " complete dates " in line:
            key, detail = line.split(" complete dates ", 1)
            scores[key] = json.loads(detail.replace("'", '"'))
    return scores


def main():
    data = json.loads((OUT / "reading_scores.json").read_text())
    final = json.loads((OUT / "final_scores.json").read_text())
    pair = "/".join(SELECTED)
    assert len(data) == len(final) == len(RUNS) == 22
    tested = sum(bool(run.get("readings")) for run in data.values())
    assert tested == 17
    variant_ids = {"R0/C0": "Round 1 source and entry replay baseline"}
    variant_ids.update({f"{k}/C10": v for k, v in RISK.items()})
    variant_ids.update({f"R6/{k}": v for k, v in COLLISION.items() if k != "C10"})
    readings = []
    print("| Risk / collision | Extra / missed next entries | Exact runs with bars |")
    print("|---|---:|---:|")
    for label, name in variant_ids.items():
        extra, missed, exact = outcome_out(label, data)
        readings.append({"reading": f"{label} — {name}",
                         "score": f"{extra} extra / {missed} missed conditioned entries, "
                                  f"{exact}/{tested} runs exact"})
        print(f"| {label} | {extra} / {missed} | {exact}/{tested} |")
    print()

    for label, result in fill_out().items():
        readings.append({"reading": f"{label} — {FILLS[label]}",
                         "score": f"{result['extra']} extra / {result['missing']} missing execution rows "
                                  "across 17 replays, omitting truncated final dates"})
        print(label, dict(result))

    for label, result in diag_out().items():
        readings.append({"reading": f"{label} — {DIAGNOSTICS[label]}",
                         "score": f"{result['extra']} extra / {result['missing']} missing NG execution rows "
                                  "through the last complete date"})
    print()
    print("| Native run | Market / bar interval | Oracle rows | "
          "Old native extra / missing | Revised replay extra / missing | Expected |")
    print("|---|---|---:|---:|---:|---|")
    expected = {}
    for run in RUNS:
        data_for_run = final[run.label]
        estimate = data_for_run.get("readings", {}).get(pair)
        baseline = data_for_run["baseline_native"]
        status = EXPECTED_NG if run.market == "NG" else "identical"
        expected[run.name] = status
        if estimate:
            replay = estimate["replay"]
            truncated = any(data_for_run["trade_stamps_missing_from_bars"].values())
            if truncated:
                replay = estimate["replay_through_last_complete_date"]
            assert run.market == "NG" or replay["extra"] == replay["missing"] == 0
            measurement = f"{replay['extra']} / {replay['missing']}" + (" †" if truncated else "")
        else:
            assert data_for_run["baseline_byte_identical"]
            assert not data_for_run["native_controls"]["potential_collision_release"]
            assert not data_for_run["native_controls"]["entries_after_gross_halt"]
            measurement = "ledger check"
        old = f"{baseline['extra']} / {baseline['missing']}"
        outcome = "3 extra / 1 missing" if run.market == "NG" else "identical"
        print(f"| v3_{run.number} | {run.market} {run.minutes}m | "
              f"{baseline['oracle']:,} | {old} | {measurement} | {outcome} |")

    output = {
        "base": "Strategy3Enhanced",
        "classes": ["Strategy3EnhancedIndep"],
        "verdict": "partial",
        "changes": [
            "Refine the historical same-bar reversal stop latch using the order of the old target "
            "and new stop, and the reachability of the old stop.",
            "Measure daily closed-trade currency as the change from the start-of-date net of "
            "separately accumulated lifetime gross gains and losses.",
            "Latch the inclusive loss halt until the Central calendar date changes.",
        ],
        "expected_per_run": expected,
        "unresolved": [
            "NG 2026-01-23: three native short trades are absent from the oracle despite eligible "
            "signals in the supplied bars. NG 2026-01-26: supplied PFE bars do not request the "
            "oracle's 06:12 short. Tested session omissions do not explain both dates exactly.",
            "The revised source needs native NinjaTrader 8.1.7.2 compilation and exports. "
            "Five matched contracts were checked with their trade ledgers instead of OHLC replay.",
        ],
        "readings_tried": readings,
    }
    (OUT.parent / "RESULT.json").write_text(json.dumps(output, indent=2) + "\n")


if __name__ == "__main__":
    main()
