"""Build machine-readable results and the complete human-readable score table."""
import json
import re
from pathlib import Path

from census import DOC, KEY

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SELECTED = "BO "
ORACLE_COUNT = 78
ORACLE_NET = 5760.0
HEADER = "## Fixed readings and scores"


def box_run(instrument, start, directory):
    return {
        "class": "Strategy159Indep",
        "instrument": instrument,
        "bar_type": "Minute",
        "bar_value": 5,
        "from": start,
        "to": "11/13/2026",
        "trading_hours": "<Use instrument settings>",
        "params": {},
        "compare_with": str(directory),
    }


def main():
    scores = json.loads((HERE / "scores.json").read_text())
    chosen = next(score for score in scores if score["reading"].startswith(SELECTED))
    free = chosen["free"]
    readings = []
    table = [
        "",
        "Each row is a fixed reading. Letter references in the descriptions indicate the parent "
        "reading. Conditional entry scores below require the timestamp, side, entry signal and size. "
        "Conditional exit scores require the first exit's timestamp, order name and price. Shared "
        "means the timestamp and side agree. Identical also checks both prices, entry signal, quantity "
        "and exit timestamp and name. The selected CSV comparison additionally verifies every other "
        "exported field. Cash is before costs.",
        "",
        "| Reading | Entries | Exits | Sim trades | Shared | Identical | Sim net |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for item in scores:
        f = item["free"]
        entry = f"{item['entry_full']}/{ORACLE_COUNT}"
        exit_ = f"{item['exit']}/{ORACLE_COUNT}"
        net = f"${f['pnl']:,.2f}"
        readings.append({"reading": item["reading"], "score":
                         f"{entry} conditional entries, {exit_} conditional exits, "
                         f"{f['n']} generated, {f['shared']} shared, {f['identical']} identical, {net}"})
        name = f"**{item['reading']}**" if item is chosen else item["reading"]
        table.append(f"| {name} | {entry} | {exit_} | {f['n']} | {f['shared']} | "
                     f"{f['identical']} | {net} |")
    table.extend(["", "### Primary checkpoint and excursion readings", "",
                  "| Reading | Score |", "|---|---|"])
    label = None
    for line in (HERE / "long_window.txt").read_text().splitlines():
        if re.match(r"^[A-Z]{2} ", line):
            label = line.split(" ", 1)[0]
        if label and line.startswith("  initial regime  2"):
            count = re.search(r"([\d]+) generated trades", line).group(1)
            score = f"{count} generated versus 0 observed, same across four initial regimes"
            readings.append({"reading": f"{label} with the conditional primary history", "score": score})
            table.append(f"| {label} with the conditional primary history | {score} |")
    for line in (HERE / "excursions.txt").read_text().splitlines():
        if re.search(r": MAE \d+/78", line):
            reading, score = line.split(": ", 1)
            readings.append({"reading": f"BO excursion scope: {reading}", "score": score})
            table.append(f"| BO excursion scope: {reading} | {score} |")
    table.extend(["", "The per-reading parameters and complete conditional and free-running "
                  "details are retained in [replay.py](analysis/replay.py), "
                  "[scores.json](analysis/scores.json), and [replay_details.json](analysis/replay_details.json)."])
    findings = ROOT / "FINDINGS.md"
    main_text = findings.read_text().split(HEADER, 1)[0]
    findings.write_text(main_text + HEADER + "\n" + "\n".join(table) + "\n")

    result = {
        "base": "Strategy159",
        "classes": ["Strategy159_LIC"],
        "verdict": "exact-candidate",
        "primary_oracle": str(DOC),
        "local": {
            "window": "11/01/2025 to 11/13/2026, NQ 12-26 Minute 5, US Central, secondary oracle",
            "conditional_entry_exact": f"{chosen['entry_full']}/{ORACLE_COUNT}",
            "exit_model_exact": f"{chosen['exit']}/{ORACLE_COUNT}",
            "free_running_identical_pct": round(100 * free["identical"] / ORACLE_COUNT, 6),
            "recall": round(free["shared"] / ORACLE_COUNT, 6),
            "precision": round(free["shared"] / free["n"], 6),
            "net_sim": free["pnl"],
            "net_oracle": ORACLE_NET,
        },
        "box_runs": [
            box_run("NQ DEC26", "01/01/2019", DOC),
            box_run("NQ 12-26", "11/01/2025", KEY),
        ],
        "unresolved": [
            "Native NT 8.1.7.2 compilation and both native Analyzer export comparisons remain pending.",
            "Primary observed trades end 2022-04-19, before the local data begins. "
            "The primary's later silence matches a conditional history checkpoint, with earlier fill parity unmeasured.",
            "The saved runs do not distinguish some predictive price filters, range stop variants or submission attribution variants.",
            "Both oracles always traded one contract, so multi-contract parity is unmeasured.",
        ],
        "readings_tried": readings,
    }
    (ROOT / "RESULT.json").write_text(json.dumps(result, indent=2) + "\n")
    assert "Byte equality: True" in (HERE / "excursions.txt").read_text()
    assert chosen["entry_full"] == chosen["exit"] == free["identical"] == free["n"] == ORACLE_COUNT
    print(f"{len(scores)} trading readings, {len(readings)} total score rows.")
    print("Selected:", chosen["reading"])
    print("Both Analyzer settings saved in RESULT.json.")


if __name__ == "__main__":
    main()
