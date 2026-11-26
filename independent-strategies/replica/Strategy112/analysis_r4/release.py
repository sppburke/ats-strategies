"""Generate the result manifest and a per-run table for the selected source reading."""
import csv
from pathlib import Path
import json
import re

from compare import Reading, model, prepare, summary
from data import load

OUT = Path(__file__).resolve().parent
REFUSALS = {
    "raw_comp0": ("CompressionThreshold", 0),
    "raw_comp10": ("CompressionThreshold", 10),
    "raw_dir0": ("DirectionThreshold", 0),
    "raw_mag0": ("MagnitudeThreshold", 0),
    "raw_smooth1": ("StateSmoothBars", 1),
}

# Keep this literal synchronized with the deployed reading in Strategy112Indep.cs.
SELECTED = Reading("SMA ATR", "scaled deficit", "SMA-ATR root", "current clipped",
                   "volume dominant", "linear", "EMA", "smooth rise", "zero", "weighted EMA")


def check_source(runs):
    source = (OUT.parent / "Strategy112Indep.cs").read_text()
    panel = runs["S90","base"].panel
    properties = set(re.findall(r"public (?:int|double|bool) (\w+) \{ get; set; \}", source))
    assert properties == set(panel)
    assert source.count("[NinjaScriptProperty]") == len(properties)
    for name, expected in panel.items():
        value = re.search(rf"^\s*{name}\s*=\s*(\d+(?:\.\d+)?|true|false);",source,re.M)[1]
        actual = (value == "true") if isinstance(expected,bool) else float(value)
        assert actual == (expected if isinstance(expected,bool) else float(expected)), name
    ranges = {name:bounds for bounds,name in re.findall(
        r'\[Range\(([^)]+)\)\]\s*\[Display\(Name = "(\w+)"',source)}
    assert ranges["CompressionThreshold"] == "0.05, 1.0"
    assert ranges["DirectionThreshold"].split(",")[0] == "0.01"
    assert ranges["MagnitudeThreshold"].split(",")[0] == "0.01"
    assert ranges["StateSmoothBars"].split(",")[0] == "2"
    print("Verified 39 panel property names and defaults and the four probed bounds")


def ledger_counts():
    counts = {}
    for name in ("magnitude","direction","energy","clipping","normalization","startup",
                 "interaction","sma_atr","state"):
        p = OUT / f"{name}_scores.csv"
        with p.open(newline="") as f:
            rows = csv.reader(f)
            columns = len(next(rows))
            count = 0
            for row in rows:
                assert len(row) == columns, p
                count += 1
            counts[name] = count
    for name in ("replay_scores.jsonl", "replay_followup_scores.jsonl", "replay_rank.txt"):
        counts[name] = len((OUT/name).read_text().splitlines())
    counts["execution gap readings in census.txt"] = 2
    return counts


def emit():
    runs = load()
    check_source(runs)
    metrics, _ = model(runs, prepare(runs), SELECTED)
    counts = ledger_counts()
    print(json.dumps(counts,indent=2))
    print(summary(runs, metrics))
    table = []
    output = {}
    for frame in ("S90", "M2"):
        for (f,variant), run in runs.items():
            if f != frame:
                continue
            if run.status == "error":
                prop, value = REFUSALS[variant]
                output[run.name] = {
                    "status":"parameter_refused",
                    "parameter":prop,
                    "value":value,
                    "observed_trades":None,
                    "predicted_trades":None,
                }
                continue
            m = metrics[run.name]
            exact = m["matching_prefix_rows"] == m["observed_trades"] == m["predicted_trades"]
            reason = ("A signal diverges before or at the first differing fill" if not exact else "")
            if m["observed_last_exit"] != m["predicted_last_exit"]:
                reason += ". The resulting position history changes the first session-close exit"
            output[run.name] = {
                "status":"replay_exact" if exact else "entry_signal_divergence",
                **m,
                "extra_executions":m["predicted_trades"]-m["shared_executions"],
                "missing_executions":m["observed_trades"]-m["shared_executions"],
            }
            if reason:
                output[run.name]["reason"] = reason + "."
            table.append((frame,variant,m["observed_trades"],m["predicted_trades"],
                          m["shared_with_excursions"],m["conditional_next_exact"],
                          m["matching_prefix_rows"],m["observed_last_exit"],m["predicted_last_exit"]))
            if variant == "recorded":
                assert output[run.name] == output[runs[f,"base"].name]
    report = {
        "base":"Strategy112",
        "classes":["Strategy112Indep"],
        "verdict":"partial",
        "expected_per_run":output,
        "unresolved":[
            "The magnitude normalization, compression contribution and momentum formula are underdetermined. The selected reading produces the residuals itemized per run.",
            "ROC clipping placement and the exact warm-up edge for the regime SMA are observationally ambiguous in the direction and regime constraints.",
            "The one-bar managed quote and historical first-session-close latch reproduce observed execution behavior given entries. Trades alone omit resting and cancelled orders and the cause of the historical cutoff.",
            "Adaptive, rotation, error correction and MFE breakeven are disabled in the probes. Alternative parameter behavior for these controls, cancellation lifetime and MaxHoldMinutes is unverified.",
            "The C# source has not been compiled or run in NinjaTrader 8.1.9.1 for this round.",
        ],
        "readings_scored":sum(counts.values()),
    }
    (OUT.parent/"RESULT.json").write_text(json.dumps(report,indent=2)+"\n")
    with (OUT/"per_run.tsv").open("w", newline="") as f:
        output_rows = csv.writer(f, delimiter="\t")
        output_rows.writerow(("frame","probe","observed","predicted","exact","conditional","prefix",
                              "observed last exit","predicted last exit"))
        output_rows.writerows(table)


if __name__ == "__main__":
    emit()
