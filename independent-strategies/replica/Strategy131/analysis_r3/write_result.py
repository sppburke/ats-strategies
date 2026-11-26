#!/usr/bin/env python3
"""Build RESULT.json and the complete score table from the analysis outputs."""

import csv
import json
from collections import defaultdict

from score_readings import CANDIDATE, HERE, ORACLE_ROOT, RUN_NAMES

WORKSPACE = HERE.parent
SCORE_FIELDS = ("reference", "predicted", "entries", "exact", "extras", "misses")
SCORE_MARKER = "<!-- GENERATED SCORES -->"


def expected_outcome(run, panel, row):
    period_value = panel.get("vol_base_value", panel["bar_value"])
    result = {
        "bar_type": panel["bar_type"],
        "minutes": period_value,
        "instrument": panel["instrument"],
        "from": panel["from"],
        "to": panel["to"],
        "trading_hours": panel["trading_hours"],
        "params": {"RequireOppositeDelta": True},
    }
    if "vol_base_type" in panel:
        result.update(base_bar_type=panel["vol_base_type"], ticks_per_level=panel["bar_value"],
                      delta_type=panel["vol_delta_type"])
    result.update(oracle=str(ORACLE_ROOT / run), **{key: int(row[key]) for key in SCORE_FIELDS})
    result["expected_full_match"] = result["exact"] == result["reference"] == result["predicted"]
    result["native_verified"] = False
    return result


def write_findings(by_reading):
    path = WORKSPACE / "FINDINGS_R3.md"
    before, marker, _ = path.read_text().partition(SCORE_MARKER)
    assert marker
    count = len(by_reading)
    lines = [
        "", "", "## Complete scoring ledger", "",
        f"**{count} fixed readings** were scored, for **{count * len(RUN_NAMES)} per-run scores**.",
        "Cells show exact keyed rows / all predicted trades. The keyed denominators are 76, 14, 12 and 3.",
        "Exact rows include entry and exit prices, timestamps, names, quantity, P&L, commission,",
        "MAE, MFE, points, instrument and mode. The CSV additionally records reference entries",
        "passing the gate in isolation, entry recall and precision, extras and misses.",
        "The three forced-entry rows measure exit fidelity from the keyed fills.",
        "Full machine-readable scores (`replica/Strategy131/analysis_r3/reading_scores.csv`, regenerable, not committed)", "",
        "| Fixed reading | Minute 19–26 | Minute 25–26 | Volumetric 25–26 | Volumetric Aug–Nov 26 |",
        "|---|---:|---:|---:|---:|",
    ]
    for reading, scores in by_reading.items():
        values = [f"{scores[run]['exact']} / {scores[run]['predicted']}" for run in RUN_NAMES]
        lines.append(f"| {reading} | {' | '.join(values)} |")
    path.write_text(before + marker + "\n".join(lines) + "\n")


def main():
    by_reading = defaultdict(dict)
    with (HERE / "reading_scores.csv").open(newline="") as handle:
        for row in csv.DictReader(handle):
            reading, run = row["reading"], row["run"]
            assert run not in by_reading[reading]
            by_reading[reading][run] = row
    assert all(tuple(scores) == RUN_NAMES for scores in by_reading.values())
    panels = json.loads((HERE / "panel_readback.json").read_text())
    expected = {run: expected_outcome(run, panels[run], by_reading[CANDIDATE][run])
                for run in RUN_NAMES}
    result = {
        "base": "Strategy131",
        "classes": ["Strategy131Indep"],
        "verdict": "partial",
        "expected_per_run": expected,
        "unresolved": [
            "The shared entry selector that removes the remaining extras and repairs the six displaced Minute fills.",
            "The keyed definition of RequireOppositeDelta on Volumetric bars and its fallback on Minute bars.",
            "Native NinjaTrader compilation and execution of the revised class on the four run configurations.",
        ],
        "readings_scored": len(by_reading),
    }
    (HERE / "RESULT.json").write_text(json.dumps(result, indent=2) + "\n")
    write_findings(by_reading)


if __name__ == "__main__":
    main()
