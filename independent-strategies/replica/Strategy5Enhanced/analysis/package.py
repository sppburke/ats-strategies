"""Validate the deliverables and rebuild the result and score table."""
import ast
import hashlib
import json
import re
from datetime import datetime
from pathlib import Path

from profile import ORACLES, PANEL_NAMES, settings, trades

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ARCHIVE = Path("/mnt/data/ats-strategies/downloads/gdrive/copy-of-strategy-5-nt8__1xDzPqJqZ2y1h91weOUlu9sAd-niWJeUB/src")
CLASS = "Strategy5EnhancedIndep"
SCORE_FROM = "<!-- SCORES START -->"
SCORE_TO = "<!-- SCORES END -->"

ANALYZER_DEFAULTS = {
    "Calculate": "Calculate.OnBarClose",
    "DefaultQuantity": "1",
    "EntriesPerDirection": "1",
    "EntryHandling": "EntryHandling.AllEntries",
    "IsExitOnSessionCloseStrategy": "true",
    "IsFillLimitOnTouch": "false",
    "MaximumBarsLookBack": "MaximumBarsLookBack.TwoHundredFiftySix",
    "OrderFillResolution": "OrderFillResolution.Standard",
    "Slippage": "2",
    "TimeInForce": "TimeInForce.Gtc",
    "BarsRequiredToTrade": "50",
}


def csharp_literal(value):
    if isinstance(value, bool):
        return str(value).lower()
    if isinstance(value, str) and value.endswith((" AM", " PM")):
        t = datetime.strptime(value, "%I:%M %p").time()
        return str(t.hour * 10000 + t.minute * 100 + t.second)
    return str(value)


def validate_source(panels):
    code = (ROOT / f"{CLASS}.cs").read_text()
    assert f'public class {CLASS} : Strategy' in code
    assert f'Name = "{CLASS}";' in code
    assert "namespace NinjaTrader.NinjaScript.Strategies" in code
    decls = set(re.findall(r"\[NinjaScriptProperty\](?:(?!public ).)*?public (?:int|bool|double) (\w+) \{ get; set; \}", code, re.S))
    assert decls == set(PANEL_NAMES)
    defaults = dict(ANALYZER_DEFAULTS)
    for name in PANEL_NAMES:
        assert len({p[name] for p in panels.values()}) == 1
        defaults[name] = csharp_literal(panels["range36"][name])
    for prop, literal in defaults.items():
        assert re.search(rf"^\s*{prop} = {re.escape(literal)};$", code, re.M), (prop, literal)
    assert code.count("{") == code.count("}")
    for literal in ('"Long"', '"Short"', '"MACD Exit"'):
        assert literal in code
    for path in HERE.glob("*.py"):
        ast.parse(path.read_text(), filename=str(path))
    indicator = (ROOT / "DoubleStochasticsinput.cs").read_bytes()
    assert indicator == (ARCHIVE / "Indicators" / "DoubleStochasticsinput.cs").read_bytes()
    print(f"{len(decls)} panel properties and {len(ANALYZER_DEFAULTS)} Analyzer defaults verified")
    print(f"Open DS indicator SHA-256 {hashlib.sha256(indicator).hexdigest()}")


def describe(score):
    return (f"{score['conditional_entry_exact']} entry, {score['exit_model_exact']} exit, "
            f"{score['shared']}/{score['oracle']} recalled, {score['shared']}/{score['sim']} precise, "
            f"{score['identical']} identical, USD {score['net_sim']:,} simulated net")


def clock_score(s):
    return f"{s['entry_stamps']}/{s['oracle']} entry stamps, {s['exit_stamps']}/{s['oracle']} exit stamps, {s['entry_prices']}/{s['oracle']} exact entry prices"


def write_scores(scores):
    a, b = scores["minute15"], scores["minute44"]
    names = [k for k in a if k != "clock controls"]
    lines = [
        "Each single-change reading holds the first replay's other assumptions fixed. Except where "
        "a row says full window, the table excludes the first 300 bars of each requested run. "
        "Each cell reports conditional next entry, conditional exit, shared entries over oracle "
        "and simulated totals, identical executions, and simulated net P&L.",
        "",
        "| Rule or fill reading | 15-minute | 44-minute |",
        "|---|---|---|",
    ]
    readings = []
    for key in names:
        left, right = describe(a[key]), describe(b[key])
        readings.append({"reading": key, "score": f"15m {left} | 44m {right}"})
        lines.append(f"| {key} | {left} | {right} |")
    lines.extend(("", "| Alignment reading | 15-minute | 44-minute |", "|---|---|---|"))
    for clock, s in a["clock controls"].items():
        left, right = clock_score(s), clock_score(b["clock controls"][clock])
        readings.append({"reading": f"bar alignment {clock}", "score": f"15m {left} | 44m {right}"})
        lines.append(f"| {clock} | {left} | {right} |")
    lines.extend(("", "The oracle and final replay share these order-sensitive execution checksums.", ""))
    for label, score in scores.items():
        fingerprint = score["full window combined"]["oracle_execution_sha256"]
        lines.append(f"- {label}  {chr(96)}{fingerprint}{chr(96)}")
    findings = ROOT / "FINDINGS.md"
    before, delim, after = findings.read_text().partition(SCORE_FROM)
    _, end, rest = after.partition(SCORE_TO)
    assert delim and end
    findings.write_text(before + SCORE_FROM + "\n\n" + "\n".join(lines) + "\n\n" + SCORE_TO + rest)
    return readings


def main():
    panels = {name: settings(path) for name, path in ORACLES.items()}
    validate_source(panels)
    scores = json.loads((HERE / "scores.json").read_text())
    for label, result in scores.items():
        full = result["full window combined"]
        n = len(trades(ORACLES[label]))
        assert full["conditional_entry_exact"] == f"{n - 1}/{n - 1}"
        assert full["exit_model_exact"] == f"{n}/{n}"
        assert full["shared"] == full["identical"] == full["sim"] == full["oracle"] == n
        assert full["oracle_execution_sha256"] == full["sim_execution_sha256"]
        assert full["net_oracle"] == full["net_sim"]
        print(f"{label} full window: {describe(full)}. Canonical hashes match.")

    box_runs = []
    for name, p in panels.items():
        box_runs.append({
            "class": CLASS,
            "instrument": p["instrument_applied"],
            "bar_type": p["bar_type_applied"],
            "bar_value": int(p["bar_value_applied"]),
            "from": p["from_applied"],
            "to": p["to_applied"],
            "trading_hours": p["TradingHoursInstance"],
            "params": {},
            "compare_with": str(ORACLES[name]),
        })
    final = scores["minute15"]["full window combined"]
    result = {
        "base": "Strategy5Enhanced",
        "classes": [CLASS],
        "verdict": "exact-candidate",
        "primary_oracle": str(ORACLES["range36"]),
        "local": {
            "window": "NQ DEC26 Minute 15, 01/01/2023 to 11/13/2026, CME US Index Futures ETH",
            "conditional_entry_exact": final["conditional_entry_exact"],
            "exit_model_exact": final["exit_model_exact"],
            "free_running_identical_pct": final["identical_pct"],
            "recall": final["recall"],
            "precision": final["precision"],
            "net_sim": final["net_sim"],
            "net_oracle": final["net_oracle"],
        },
        "box_runs": box_runs,
        "unresolved": [
            "Native NT8 8.1.7.2 compilation and all three native trade comparisons remain pending.",
            "The primary 5,451-trade Range 36 oracle requires the original tick/range history.",
            "Local equivalence covers ten execution fields. Native CSV byte equality and MAE/MFE remain unverified.",
            "Inclusive DS and strict DS tie on the minute data. The class uses the open-source inclusive comparisons.",
            "Opening market versus gap-through bracket priority is unobserved in the minute oracles.",
            "Optional session, week-of-month, trailing, daily and drawdown behavior is unverified against enabled keyed runs.",
        ],
        "readings_tried": write_scores(scores),
    }
    (ROOT / "RESULT.json").write_text(json.dumps(result, indent=2) + "\n")
    assert len(result["box_runs"]) == len(ORACLES)
    print(f"Generated RESULT.json and FINDINGS.md scores for {len(result['readings_tried'])} readings and 3 native runs")


if __name__ == "__main__":
    main()
