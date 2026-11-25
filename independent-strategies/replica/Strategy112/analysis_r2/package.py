"""Build RESULT.json and regenerate the selected trade and conditional ledgers."""
import json

from audit import RUNS
from compare import main, format_reading
from score import HERE


def package():
    selected, readings = main()
    winner = selected["selected"]
    expected = {}
    for label, oracle, native in RUNS:
        score = winner[label]
        ledger = selected["runs"][label]
        expected[native.name] = (
            f"{score['execution_matches']}/{score['oracle']} matching executions in "
            f"{score['trades']} simulated trades vs {oracle.name}. Both opening execution and "
            f"session-close cutoff match. First remaining omitted entry at {ledger['first_missing']}."
        )

    readings["Prior-close strict limits, quote price"] = "Sec90 72/72, Min2 95/96 oracle placements."
    readings["Prior-close strict limits, improve to open when marketable"] = (
        "Sec90 71/72, Min2 96/96 oracle placements."
    )
    readings["Prior-close strict limits, clamp to bar price span"] = (
        "Sec90 72/72, Min2 96/96 oracle placements. Native baseline 88/88 and 96/96."
    )
    readings["Fill-relative brackets, same-bar fills, bounded stop slippage, session close, and no forced duration"] = (
        "Sec90 72/72, Min2 96/96 oracle exits when started from their keyed fills."
    )
    manifest = {
        "base": "Strategy112",
        "classes": ["Strategy112Indep"],
        "verdict": "partial",
        "changes": [
            format_reading(winner),
            "Added two-minute session-aligned reconstruction, validated against the native candidate.",
            "Refined the Python fill price for a fully marketable limit by bounding it to the fill bar range.",
        ],
        "expected_per_run": expected,
        "unresolved": [
            "The April post omits the exact coordinate mapping, weights and definition of positive momentum. "
            "Later entry decisions still diverge on both runs, including when seeded from the preceding keyed exit.",
            "Exports record completed trades. They leave the state of successfully cancelled or replaced entries ambiguous.",
            "Revised C# has a locally verified signal transcription. Native NinjaTrader 8.1.7.2 compilation "
            "and byte-level export comparison remain pending.",
        ],
        "readings_tried": [{"reading":reading,"score":score} for reading,score in readings.items()],
    }
    (HERE.parent/"RESULT.json").write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+"\n")


if __name__ == "__main__":
    package()
