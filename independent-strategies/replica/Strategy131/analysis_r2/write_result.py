#!/usr/bin/env python3
"""Check the retained source and assemble the machine-readable Round 2 result."""

import csv
import json
from collections import defaultdict

from replay import HERE, NATIVE, ORACLE_DIRS, ORACLES, REPLICATION, RUNS, load_trades, score

BASELINE = "Round 1 baseline / unavailable delta bypass"
FORCED = "Forced-entry exit / force"
BASE = "Strategy131"


def code_without_comments(path):
    return [line.strip() for line in path.read_text().splitlines()
            if line.strip() and not line.lstrip().startswith("//")]


def main():
    root = HERE.parent
    filename = "Strategy131Indep.cs"
    assert code_without_comments(root / filename) == code_without_comments(
        REPLICATION / BASE / filename)

    readings = defaultdict(dict)
    with (HERE / "reading_scores.csv").open(newline="") as handle:
        for r in csv.DictReader(handle):
            assert r["run"] not in readings[r["reading"]]
            readings[r["reading"]][r["run"]] = r

    expected = {}
    primary = RUNS[0]
    assert not any(int(r[primary]["native_shared_entries_lost"]) == 0 and
                   int(r[primary]["extras"]) < int(readings[BASELINE][primary]["extras"])
                   for name, r in readings.items() if not name.startswith("Forced-entry"))
    previous_keyed = previous_native = None
    for run, ref in zip(RUNS, ORACLE_DIRS):
        keyed = load_trades(ORACLES / ref / "trades.csv")
        native = load_trades(NATIVE / run / "trades.csv")
        if previous_keyed is not None:
            for longer, shorter in [(previous_keyed, keyed), (previous_native, native)]:
                maps = {t.identity: t.comparable for t in longer}
                assert all(maps[t.identity] == t.comparable for t in shorter)
        previous_keyed, previous_native = keyed, native
        row = readings[BASELINE][run]
        measured = score(native, keyed)
        for metric in ("predicted", "reference", "exact", "extras", "misses"):
            assert int(row[metric]) == measured[metric]
        assert int(readings[FORCED][run]["exact"]) == len(keyed)
        expected[run] = (
            f"{row['exact']}/{row['reference']} exact keyed rows from {row['predicted']} predicted trades. "
            f"{row['extras']} extras and {row['misses']} missing. "
            "The comments-only revision preserves the native candidate behavior."
        )

    tests = []
    for name, runs in readings.items():
        assert set(runs) == set(RUNS), name
        parts = []
        for run in RUNS:
            r = runs[run]
            parts.append(f"{run} {r['exact']}/{r['reference']} exact from {r['predicted']} "
                         f"predicted, {r['extras']} extras, {r['misses']} missing, "
                         f"{r['native_shared_entries_lost']} previously matched entries lost")
        tests.append({"reading": name, "score": ". ".join(parts)})

    result = {
        "base": BASE,
        "classes": ["Strategy131Indep"],
        "verdict": "partial",
        "changes": [
            "Updated source comments to reference the full native-bar comparison and document the candidate's Minute delta bypass.",
            "Replayed and verified all 172 native candidate rows, and verified the existing reversal on all 76 long-run and 14 short-run keyed fills.",
            "Recorded both first divergences, the complete keyed and extra-trade ledgers, all six displaced fills, and all fixed reading scores.",
        ],
        "expected_per_run": expected,
        "unresolved": [
            "The keyed Minute entry selector is unidentified. None of the tested fixed entry readings improves the full run while preserving every previously matched entry.",
            "Minute OHLCV cannot identify a historical aggressor delta series or establish whether the keyed run used one.",
            "The comments-only source revision has no new NinjaTrader run from this workspace. Fidelity is based on the supplied native exports and the verified Python replay.",
        ],
        "readings_tried": tests,
    }
    with (root / "RESULT.json").open("w") as handle:
        json.dump(result, handle, indent=2)
        handle.write("\n")
    print(f"Verified source, export overlap and {len(tests)} readings across both runs.")


if __name__ == "__main__":
    main()
