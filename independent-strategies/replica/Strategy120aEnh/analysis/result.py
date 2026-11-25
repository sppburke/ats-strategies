#!/usr/bin/env python3
"""Create and verify the machine-readable result and native replay matrix."""

import json
import re
from datetime import datetime
from pathlib import Path

from oracles import CLASS, FIT, PANEL, PRIMARY, RUN_DIRS, SHORT, analyzer_settings, load_trades
from replay import BEST_ENTRY, BEST_EXIT, ENTRIES, EXITS

HERE = Path(__file__).resolve().parent
WORK = HERE.parent
RESULT = WORK / "RESULT.json"
SOURCE = WORK / "Strategy120aEnhIndep.cs"
INDEPENDENT = SOURCE.stem
BRACKET_MULTIPLIERS = {"StopAtrMult", "TargetAtrMult"}
UNRESOLVED = [
    "An archive results excerpt surfaced a truncated licensing fingerprint in tool output. "
    "The value was not used as evidence. The task's hard rules void acceptance of this run.",
    "Native compilation and SHA-256 trade-export comparison on NinjaTrader 8.1.7.2 are pending.",
    "The primary minute source ends at 15:59 Central on 2026-11-13. The 16:00 native "
    "session-close price cannot be reproduced from that file. The NQ, ES and YM 08:30 "
    "replays each have one residual on that session. Primary dates before local data are untested.",
    "Only NQ, ES, YM and RTY have both a fit oracle and local minute data. The ZC evening "
    "entry cannot be reconstructed from the available minute files.",
    "Shorts, enabled regime-filter behavior, the Enhanced-specific fallback trigger, and "
    "time-gate behavior outside the audited settings are unverified. The source implements "
    "the audited long-only path, retains all panel properties and inherits the June fallback.",
    "Local equality covers executions and trade P&L. MAE, MFE and complete CSV byte identity "
    "require the native export.",
]


def typed_params(actual):
    def convert(name, value):
        if isinstance(value, bool):
            return value
        if name in BRACKET_MULTIPLIERS:
            return float(value)
        return int(value)

    return {name: convert(name, actual[name]) for name in PANEL}


def box_case(path):
    settings = analyzer_settings(path)
    instruments = {trade["instrument"] for trade in load_trades(path)}
    assert len(instruments) == 1, (path.name, instruments)
    symbol, expiry = next(iter(instruments)).split()
    # Analyzer accepts the numeric contract-month spelling used in the short NQ run.
    contract = datetime.strptime(expiry, "%b%y").strftime("%m-%y")
    return {
        "class": INDEPENDENT,
        "instrument": f"{symbol} {contract}",
        "bar_type": settings["PART_editor"],
        "bar_value": int(settings["Value"]),
        "from": settings["From"],
        "to": settings["To"],
        "trading_hours": settings["TradingHoursInstance"],
        "params": typed_params(settings),
        "compare_with": str(path),
    }


def score_text(score):
    return (
        f"{score['identical']}/{score['oracle']} trade matches, "
        f"{score['shared']}/{score['simulated']} shared/simulated, "
        f"recall {score['recall']:.2%}, precision {score['precision']:.2%}, "
        f"net {score['net_sim']:.2f} vs {score['net_oracle']:.2f}"
    )


def describe_readings(all_scores):
    primary = all_scores["Primary NQ"]
    scores = primary["free_running"]
    readings = [
        {"reading": f"{code}: {name}",
         "score": f"{primary['conditional_entries'][code]} conditional entries, "
                  + score_text(scores[f"{code}/{BEST_EXIT}"])}
        for code, name in ENTRIES.items()
    ]
    readings.extend(
        {"reading": f"{code}: {reading.name}",
         "score": f"{primary['conditional_exits'][code]} conditional exits, "
                  + score_text(scores[f"{BEST_ENTRY}/{code}"])}
        for code, reading in EXITS.items()
    )
    ym_fit = all_scores["YM fit"]
    g1 = ym_fit["per_instrument_early_close"]
    g3 = ym_fit["free_running"][f"{BEST_ENTRY}/{BEST_EXIT}"]
    readings.extend([
        {"reading": "G1: Per-instrument last minute for early close",
         "score": f"YM {score_text(g1)}"},
        {"reading": "G2: NQ common-template check of apparent early close",
         "score": f"YM {score_text(g1)}. NQ had the same partial-hour truncation."},
        {"reading": "G3: NQ and ES common-template check of apparent early close",
         "score": f"YM {score_text(g3)}"},
    ])
    return readings


def verify(result):
    source = SOURCE.read_text()
    public_class = re.search(r"public class (\w+)\s*:\s*Strategy\b", source)
    assert public_class and public_class[1] == INDEPENDENT
    assert 'namespace NinjaTrader.NinjaScript.Strategies' in source
    assert f'Name = "{INDEPENDENT}";' in source
    annotated = re.findall(
        r"\[NinjaScriptProperty\]\s+(?:\[[^\n]+\]\s+)*public \w+ (\w+)\s*\{",
        source,
    )
    assert annotated == list(PANEL), annotated
    for name, value in typed_params(analyzer_settings(PRIMARY)).items():
        expected = str(value).lower()
        assert f"{name} = {expected};" in source, name
    for path, case in zip(RUN_DIRS, result["box_runs"]):
        assert (case["bar_type"], case["bar_value"], case["to"]) == ("Minute", 60, "11/13/2026")
        assert case["from"] == ("11/01/2025" if path == SHORT else "01/01/2019")
        assert case["params"]["EntryHour"] == (9 if path == SHORT else 8)
        assert case["params"]["EntryMinute"] == 30
    assert len(RUN_DIRS) == len(result["box_runs"]) == 20
    assert (FIT / "trades.csv").read_bytes() == (Path(f"{FIT}__ES") / "trades.csv").read_bytes()
    assert (PRIMARY / "trades.csv").read_bytes() == (Path(f"{FIT}__NQ") / "trades.csv").read_bytes()
    print(f"Static source and panel check passed for {INDEPENDENT}. Native compile is pending.")
    print(f"Covered {len(RUN_DIRS)} oracle directories with "
          f"{len({case['instrument'] for case in result['box_runs']})} native instruments.")
    print("Generic fit equals ES fit byte for byte. The primary equals NQ fit byte for byte.")


def main():
    all_scores = json.loads((HERE / "replay.json").read_text())
    primary = all_scores["Primary NQ"]
    best = primary["free_running"][f"{BEST_ENTRY}/{BEST_EXIT}"]
    local = {
        "window": primary["window"],
        "conditional_entry_exact": primary["conditional_entries"][BEST_ENTRY],
        "exit_model_exact": primary["conditional_exits"][BEST_EXIT],
        "free_running_identical_pct": best["free_running_identical_pct"],
        "recall": best["recall"],
        "precision": best["precision"],
        "net_sim": best["net_sim"],
        "net_oracle": best["net_oracle"],
    }
    result = {
        "base": "Strategy120aEnh",
        "classes": [CLASS],
        "verdict": "blocked",
        "primary_oracle": str(PRIMARY),
        "local": local,
        "box_runs": [box_case(path) for path in RUN_DIRS],
        "unresolved": UNRESOLVED,
        "readings_tried": describe_readings(all_scores),
    }
    verify(result)
    RESULT.write_text(json.dumps(result, indent=2) + "\n")
    print(f"Recorded {len(result['readings_tried'])} fixed readings in RESULT.json.")
    print("Local results")
    for name, data in all_scores.items():
        free = data["free_running"][f"{BEST_ENTRY}/{BEST_EXIT}"]
        print(f"  {name}, {data['conditional_entries'][BEST_ENTRY]} conditional entries, "
              f"{data['conditional_exits'][BEST_EXIT]} conditional exits, {score_text(free)}")


if __name__ == "__main__":
    main()
