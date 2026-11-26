"""Generate the run manifest and compact per-run comparison from the replay ledgers."""
import csv
import json
from fractions import Fraction

from data import load
from screen import OUT

LEDGERS = (
    "standalone_scores.csv", "execution_scores.csv", "core_scores.csv", "refine_scores.csv",
    "intervention_scores.csv", "offset_scores.csv", "roles_scores.csv", "special_core_scores.csv",
    "special_scores.csv", "final_core_scores.csv", "final_full_scores.csv", "coil_scores.csv",
    "geometry_core_scores.csv", "geometry_full_scores.csv", "window_scores.csv",
    "selected_window_scores.csv", "selected_decision_scores.csv",
    "replay_baseline.jsonl", "replay_followup.jsonl", "replay_capped.jsonl", "replay_bounded.jsonl",
)


def evaluated_replays():
    for name in LEDGERS:
        if not name.endswith(".jsonl"):
            continue
        with (OUT/name).open() as stream:
            for line in stream:
                yield json.loads(line)


def raw_f1(row):
    s = row["score"]
    return Fraction(2*s["raw shared"], s["raw observed"]+s["raw predicted"])


def select(runs):
    preserve = [61,85]  # Round 4 recorded execution overlaps.
    allowable = [row for row in evaluated_replays()
                 if all(x >= y for x,y in zip(row["score"]["base shared"],preserve))
                 and all(row["runs"][run.name]["predicted_trades"] == 0
                         for run in runs.values() if run.status == "no_trades")]
    return max(allowable,key=lambda r:(raw_f1(r),r["score"]["raw shared"],r["score"]["raw conditional"]))


def ledger_counts():
    output = {}
    for name in LEDGERS:
        with (OUT/name).open(newline="") as stream:
            if name.endswith(".csv"):
                rows = csv.reader(stream)
                n = len(next(rows))
                count = 0
                for row in rows:
                    assert len(row) == n, (name,count)
                    count += 1
            else:
                count = sum(1 for line in stream if json.loads(line)["score"])
            output[name] = count
    return output


def reason(stats):
    residual = stats["first_conditional_residual"]
    evidence = "The free-running entry path diverges"
    if residual is not None:
        i = residual["candidate_first_decision_bar"]
        if i is not None and i < residual["keyed_decision_bar"]:
            evidence = "The first conditional mismatch is an executable entry before the keyed decision"
        elif i is not None:
            evidence = "The first conditional mismatch is a different entry side on the keyed decision bar"
        elif residual["keyed_smoothed_magnitude"] <= residual["magnitude_threshold"]:
            evidence = "The replica's magnitude falls at or below the threshold at the first missed keyed decision"
        elif residual["keyed_smoothed_magnitude"] <= residual["keyed_previous_smoothed_magnitude"]:
            evidence = "The replica's magnitude fails to rise at the first missed keyed decision"
        elif abs(residual["keyed_direction"]) <= residual["direction_threshold"]:
            evidence = "The replica's direction fails its threshold at the first missed keyed decision"
        else:
            evidence = "The first keyed decision is missed under the replica's remaining entry conditions"
    if stats["observed_last_exit"] != stats["predicted_last_exit"]:
        evidence += ". The position history changes the terminal session-close exit"
    return evidence + "."


def emit():
    runs = load()
    chosen = select(runs)
    results = {}
    table = []
    for (frame,variant),run in runs.items():
        if run.status == "parameter_refused":
            results[run.name] = {
                "status":"parameter_refused",
                "refused_settings":{p:run.requested[p] for p in run.mismatch},
                "observed_trades":None,
                "predicted_trades":None,
            }
            continue
        stats = chosen["runs"][run.name]
        exact = stats["observed_trades"] == stats["predicted_trades"] == stats["matching_prefix_rows"]
        status = "replay_exact" if exact else "entry_signal_divergence"
        results[run.name] = {"status":status,"capture_status":run.status,**stats}
        if not exact:
            results[run.name]["reason"] = reason(stats)
        if variant == "recorded":
            assert results[run.name] == results[runs[frame,"base"].name]
        table.append((frame,variant,run.name,status,stats["observed_trades"],stats["predicted_trades"],
                      stats["shared_with_excursions"],stats["conditional_next_exact"],
                      stats["matching_prefix_rows"],stats["observed_last_exit"],stats["predicted_last_exit"]))
    counts = ledger_counts()
    manifest = {
        "base":"Strategy112",
        "classes":["Strategy112Indep"],
        "verdict":"partial",
        "expected_per_run":results,
        "unresolved":[
            "No scored magnitude normalization, compression term and momentum rule reproduces all raw entries. Differences and first conditional residuals are itemized per run.",
            "Zero trades at magnitude 1.0 and 2.0 constrain the tested scale. The exact cap placement and whether the keyed reading is intrinsically bounded remain unresolved.",
            "The direction reading agrees with exposed raw entries. Earlier observational ambiguity in ROC clipping and regime SMA readiness remains.",
            "One-bar limit replacement and the historical stop after the first session-close liquidation explain observed fills. Completed trades give limited information about pending orders and the reason for the terminal behavior.",
            "Adaptive, rotation, error-correction and MFE breakeven branches lack active probes. Duration and limit-lifetime behavior remain unverified.",
            "The revised C# has not been compiled or run in NinjaTrader 8.1.9.1 in this workspace.",
        ],
        "readings_scored":sum(counts.values()),
    }
    (OUT.parent/"RESULT.json").write_text(json.dumps(manifest,indent=2)+"\n")
    with (OUT/"per_run.tsv").open("w",newline="") as stream:
        log = csv.writer(stream,delimiter="\t")
        log.writerow(("frame","probe","run","status","observed","predicted","shared",
                      "conditional exact","matching prefix","observed last exit","predicted last exit"))
        log.writerows(table)
    print("Selected reading",json.dumps(chosen["reading"],sort_keys=True))
    print("Selected scores",json.dumps(chosen["score"],sort_keys=True))
    print("Raw F1",float(raw_f1(chosen)))
    print("Ledger counts",json.dumps(counts,indent=2))
    print("Total evaluations",manifest["readings_scored"])


if __name__ == "__main__":
    emit()
