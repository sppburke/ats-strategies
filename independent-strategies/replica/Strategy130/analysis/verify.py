"""Validate the artifact defaults and hashes and write the box-run manifest."""
import csv
import hashlib
import json
import re
from pathlib import Path

from common import OUTPUT, PRIMARY, SECONDARY, allowed_meta

WORKSPACE = OUTPUT.parent
SOURCE = WORKSPACE / "Strategy130Indep.cs"
RESULT = WORKSPACE / "RESULT.json"
SCORES = OUTPUT / "scores.json"

PANEL = {
    "Direction": "Both", "Quantity": "1", "MACDFast": "12", "MACDSlow": "26",
    "MACDSmooth": "9", "MACDThreshold": "2", "TrendFilterPeriod": "200",
    "SessionStartHour": "12", "SessionStartMinute": "0", "SessionEndHour": "13",
    "SessionEndMinute": "30", "StopLossTicks": "50", "TrailActivationTicks": "100",
    "TrailDistanceTicks": "60", "DailyLossFloorTicks": "50", "DailyProfitCeilingTicks": "100",
}
ANALYZER = {
    "MarketDataType": "Last", "TradingHoursInstance": "<Use instrument settings>",
    "IsStableSession": True, "IncludeCommission": False, "IsExitOnSessionCloseStrategy": True,
    "MaximumBarsLookBack": "TwoHundredFiftySix", "BarsRequiredToTrade": "200",
    "OrderFillResolution": "Standard", "IsFillLimitOnTouch": False, "Slippage": "0",
    "EntriesPerDirection": "1", "EntryHandling": "AllEntries", "SetOrderQuantity": "Strategy",
    "TimeInForce": "Gtc",
}
SOURCE_DEFAULTS = dict(PANEL, **{
    name: str(ANALYZER[name]).lower() if isinstance(ANALYZER[name], bool) else ANALYZER[name]
    for name in (
        "IncludeCommission", "IsExitOnSessionCloseStrategy", "MaximumBarsLookBack",
        "BarsRequiredToTrade", "OrderFillResolution", "IsFillLimitOnTouch", "Slippage",
        "EntriesPerDirection", "EntryHandling", "SetOrderQuantity", "TimeInForce",
    )
})
SOURCE_DEFAULTS.update(Name='"Strategy130Indep"', Calculate="OnBarClose",
                       IncludeTradeHistoryInBacktest="true")
RUNS = (
    ("primary", PRIMARY, "NQ DEC26", "Tick", 1000, "08/13/2026", "11/13/2026", 48),
    ("secondary", SECONDARY, "NQ 12-26", "Minute", 5, "11/01/2025", "11/13/2026", 91),
)


def validate_source():
    source = SOURCE.read_text()
    props = re.findall(r"\[NinjaScriptProperty\]\s*(?:\[[^\n]+\]\s*)*"
                       r"public \w+ (\w+)\s*\{ get; set; \}", source)
    assert props == list(PANEL), props
    defaults = dict(re.findall(r"^\s*(\w+) = ([^;\n]+);\s*$", source, flags=re.MULTILINE))
    for name, expected in SOURCE_DEFAULTS.items():
        actual = defaults.get(name)
        assert actual == expected or (actual and actual.endswith("." + expected)), (name, actual)
    assert "namespace NinjaTrader.NinjaScript.Strategies" in source
    assert "public class Strategy130Indep : Strategy" in source
    for signal in ("MACDLong", "MACDShort", "TrailCatchup"):
        assert f'"{signal}"' in source
    print("Static source check: 16 panel parameters, Analyzer defaults, namespace, class and signal labels.")


def validate_documentation():
    for name in ("Strategy130Indep.md", "FINDINGS.md", "STATUS.md"):
        source = (WORKSPACE / name).read_text()
        for link in re.findall(r"\]\(([^)]+)\)", source):
            path, _, line = link.partition(":")
            linked = Path(path)
            if not linked.is_absolute():
                linked = WORKSPACE / linked
            assert linked.is_file(), (name, link)
            if line and linked.name == "meta.json":
                assert allowed_meta(linked.parent, int(line)), link
            elif line:
                with linked.open() as target:
                    assert any(number == int(line) for number, _ in enumerate(target, 1)), link
    print("Documentation check: local links and cited line numbers resolve.")


def verify_run(spec, measured):
    label, run, display, bar_type, value, start, end, qty = spec
    ui = allowed_meta(run)
    expected = dict(PANEL, **ANALYZER)
    expected.update(textBox=display, PART_editor=bar_type, Value=str(value), From=start, To=end)
    assert all(ui.get(name) == setting for name, setting in expected.items())
    local = (OUTPUT / f"{label}_sim_trades.csv").read_bytes()
    keyed = (run / "trades.csv").read_bytes()
    assert local == keyed
    sha = hashlib.sha256(local).hexdigest()
    assert measured["hashes"]["bytes_equal"]
    assert measured["hashes"]["sim_sha256"] == measured["hashes"]["oracle_sha256"] == sha
    counts = measured["result"]
    assert counts["all_columns_equal"] == counts["oracle_trades"] == counts["simulated_trades"] == qty
    assert counts["conditional_entry_exact"] == counts["exit_model_exact"] == f"{qty}/{qty}"
    assert counts["net_sim"] == counts["net_oracle"]
    with (OUTPUT / f"{label}_replay.csv").open(newline="") as target:
        rows = list(csv.DictReader(target))
    assert len(rows) == qty and all(row["status"] == "all columns" for row in rows)
    print(f"{label}: {qty} exact rows, SHA-256 {sha}; panel and Analyzer settings match.")
    return {
        "class": "Strategy130Indep",
        "instrument": "NQ 12-26",
        "bar_type": bar_type,
        "bar_value": value,
        "from": start,
        "to": end,
        "trading_hours": ui["TradingHoursInstance"],
        "params": {},
        "compare_with": str(run),
    }


def log_readings(primary, secondary):
    log = []
    for p, s in zip(primary["entry_variants"], secondary["entry_variants"], strict=True):
        assert p[0] == s[0]
        log.append({"reading": f"Conditional entry | {p[0]}",
                    "score": f"Tick {p[1]}/{p[2]}, five-minute {s[1]}/{s[2]} exact"})
    for p, s in zip(primary["exit_variants"], secondary["exit_variants"], strict=True):
        assert p[0] == s[0]
        log.append({"reading": f"Conditional exit | {p[0]}",
                    "score": f"Tick {p[1]}/{p[2]}, five-minute {s[1]}/{s[2]} exact"})
    for p, s in zip(primary["excursion_variants"], secondary["excursion_variants"], strict=True):
        assert p[0] == s[0]
        log.append({"reading": f"Excursions | {p[0]}",
                    "score": f"Tick {p[1]}/{p[4]}, five-minute {s[1]}/{s[4]} all columns"})
    for (name, p), (other_name, s) in zip(
            primary["full_variants"], secondary["full_variants"], strict=True):
        assert name == other_name
        score = " | ".join(
            f"{label} {result['identical_trade_fields']}/{result['oracle_trades']} exact trade fields, "
            f"{result['shared_entries']} shared, {result['simulated_trades']} simulated, "
            f"net USD {result['net_sim']:g}" for label, result in (("Tick", p), ("five-minute", s))
        )
        log.append({"reading": f"Full replay | {name}", "score": score})
    return log


def main():
    validate_source()
    validate_documentation()
    scores = json.loads(SCORES.read_text())
    box_runs = [verify_run(spec, scores[spec[0]]) for spec in RUNS]
    primary = scores["primary"]["result"]
    result = {
        "base": "Strategy130",
        "classes": ["Strategy130Indep"],
        "verdict": "exact-candidate",
        "primary_oracle": str(PRIMARY),
        "local": {
            "window": "NQ DEC26 Tick 1000, 08/13/2026 to 11/13/2026",
            "conditional_entry_exact": primary["conditional_entry_exact"],
            "exit_model_exact": primary["exit_model_exact"],
            "free_running_identical_pct": primary["free_running_identical_pct"],
            "recall": primary["recall"] / 100,
            "precision": primary["precision"] / 100,
            "net_sim": primary["net_sim"],
            "net_oracle": primary["net_oracle"],
        },
        "box_runs": box_runs,
        "unresolved": [
            "Native NinjaTrader 8.1.7.2 compilation and Analyzer CSV replay for both windows are pending.",
            "Several daily loss accounting readings tie on both default runs. The candidate uses gross realized losses and a net realized gain ceiling by calendar date.",
            "Default runs leave profit-ceiling equality, multi-contract tick accounting, same-bar re-entry delay, catchup equality and stop/market priority unmeasured.",
        ],
        "readings_tried": log_readings(scores["primary"], scores["secondary"]),
    }
    RESULT.write_text(json.dumps(result, indent=2) + "\n")
    print(f"RESULT.json: {len(result['box_runs'])} box runs and {len(result['readings_tried'])} scored readings.")


if __name__ == "__main__":
    main()
