"""Validate the evidence inventory, score ledgers and C# panel, then write RESULT."""

import csv
import json
import re
from collections import Counter
from dataclasses import asdict

from inputs import Config, PROBES, compare_exports, load_runs
from market import HERE


SCORE_FILES = ("engine", "risk", "delta", "context", "boundary", "filtered", "residual")
SELECTED = "close/none"
STALE_SOURCE = "pr819_131_M5_2526_notime_nodelta"


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n")


def check_panel():
    """Check the deliverable's public properties and defaults against the panel."""
    text = (HERE.parent / "Strategy131Indep.cs").read_text()
    defaults = text.split("if (State == State.SetDefaults)", 1)[1].split("else if", 1)[0]
    c = asdict(Config())
    properties = re.findall(
        r'\[NinjaScriptProperty\]\s*(?:\[Range\([^\n]+\)\]\s*)?'
        r'\[Display\([^\n]+\)\]\s*public \w+ (\w+) \{ get; set; \}', text)
    assert set(properties) == set(c) - {"BarsRequiredToTrade", "IsExitOnSessionCloseStrategy"}
    for name, value in c.items():
        literal = ("Strategy131Direction." + value if isinstance(value, str)
                   else json.dumps(value))
        assert re.search(r"\b" + re.escape(name + " = " + literal + ";"), defaults), name
    choices = re.search(r"enum Strategy131Direction\s*\{([^}]+)\}", text)
    assert {s.strip() for s in choices[1].split(",")} == {"Long", "Short", "Both"}


def package():
    check_panel()
    runs = load_runs()
    valid = {r.name for r in runs if r.config}
    controls = {r.name for r in runs if r.config and not r.config.RequireOppositeDelta}
    queued = set()
    for file in ("queue_pr819.json", "queue_pr819f.json"):
        with (PROBES / file).open() as handle:
            for line in handle:
                # Capture only known run identifiers, leaving related fields unread.
                match = re.search(r'"(pr819f?_131_\w+)"', line)
                if match:
                    queued.add(match[1])
    assert queued == {r.name for r in runs if r.name.startswith("pr819")}
    hashes = compare_exports(runs)
    assert all(row["byte_equal"] for row in hashes)
    write_json(HERE / "export_hashes.json", hashes)
    counts = {}
    selected = {}
    comparisons = 0
    for name in SCORE_FILES:
        file = HERE / f"{name}_scores.csv"
        by_reading = Counter()
        with file.open(newline="") as handle:
            for row in csv.DictReader(handle):
                label, run = row["reading"], row["run"]
                assert run in (controls if name in ("engine", "risk", "residual") else valid)
                by_reading[label] += 1
                comparisons += 1
                if name == "filtered" and label == SELECTED:
                    assert run not in selected
                    selected[run] = {k: int(row[k]) for k in
                                     ("reference", "predicted", "entries", "exit_fills",
                                      "exact", "extras", "misses")}
        counts[name] = len(by_reading)
        expected = len(controls) if name in ("engine", "risk", "residual") else len(valid)
        if name == "risk":
            expected *= 2
        assert set(by_reading.values()) == {expected}, (name, by_reading)
    assert set(selected) == valid

    per_run = {}
    for r in runs:
        results = {
            "bar_type": "Minute" if r.series == "M5" else "Order Flow Volumetric",
            "minutes": 5,
            "instrument": "NQ 12-26",
            "timezone": "US Central",
            "from": r.start.isoformat(),
            "to": r.end.isoformat(),
            "oracle": str(r.path.parent),
            "probe_status": r.status,
            "trades_csv_present": r.trade_file,
            "exported_rows": len(r.trades),
            "params": r.panel if r.config else None,
            "native_verified": False,
        }
        if r.series == "OFV5":
            results.update(volumetric_base="Minute", delta_type="BidAsk", ticks_per_level=1)
        if r.config:
            result = selected[r.name]
            assert len(r.trades) == result["reference"]
            assert result["exact"] <= result["entries"] <= result["reference"]
            assert result["extras"] + result["entries"] == result["predicted"]
            assert result["misses"] + result["entries"] == result["reference"]
            full_match = result["exact"] == result["reference"] == result["predicted"]
            results.update(result, expected_full_match=full_match)
        else:
            assert r.status == "error"
            results.update(reference=None, predicted=None, entries=None, exit_fills=None,
                           exact=None, extras=None, misses=None, expected_full_match=None,
                           stale_export_matches=STALE_SOURCE)
        per_run[r.name] = results
    result = {
        "base": "Strategy131",
        "classes": ["Strategy131Indep"],
        "verdict": "partial",
        "expected_per_run": per_run,
        "unresolved": [
            "The six successful delta-disabled runs have surplus entries even though all keyed rows, including exits and excursions, match. Their exclusion mechanism remains unidentified.",
            "The first direction attempts returned error status with stale trade files. The successful follow-up direction probes match.",
            "Native NinjaTrader compilation and replay of the revised class are unverified.",
        ],
        "readings_scored": sum(counts.values()),
        "reading_counts": counts,
        "per_run_scores": comparisons,
    }
    write_json(HERE.parent / "RESULT.json", result)
    print(f"{len(valid)} valid runs, {len(runs) - len(valid)} failed probes, "
          f"{sum(r['expected_full_match'] is True for r in per_run.values())} full replay matches, "
          f"{result['readings_scored']} scored readings, {comparisons} per-run scores.")


if __name__ == "__main__":
    package()
