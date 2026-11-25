"""Check source defaults, saved run specifications, script syntax and offline CSV identity."""
import ast
import hashlib
import json
import re
from pathlib import Path

from census import DOC, KEY, PANEL, settings

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SOURCE = ROOT / "Strategy159Indep.cs"
EXPECTED_HASH = "b2663bb2015c0ff88c158258d9c27c53c07ad8423bfa712446e817be1d88444e"
STRATEGY_DEFAULTS = {
    "Calculate": "Calculate.OnBarClose",
    "EntriesPerDirection": "1",
    "EntryHandling": "EntryHandling.AllEntries",
    "IsExitOnSessionCloseStrategy": "true",
    "IsFillLimitOnTouch": "false",
    "IncludeCommission": "false",
    "IncludeTradeHistoryInBacktest": "true",
    "MaximumBarsLookBack": "MaximumBarsLookBack.TwoHundredFiftySix",
    "OrderFillResolution": "OrderFillResolution.Standard",
    "Slippage": "0",
    "TimeInForce": "TimeInForce.Gtc",
    "BarsRequiredToTrade": "20",
}


def main():
    for script in HERE.glob("*.py"):
        ast.parse(script.read_text(), filename=str(script))
    source = SOURCE.read_text()
    assert re.search(r'public class Strategy159Indep\s*:\s*Strategy', source)
    assert 'Name = "Strategy159Indep";' in source
    assert 'namespace NinjaTrader.NinjaScript.Strategies' in source
    assert source.count("{") == source.count("}")
    props = re.findall(r'\[NinjaScriptProperty\]\s*(?:\[[^\n]+\]\s*)+(?://[^\n]+\n\s*)?'
                       r'public (?:bool|int|double) (\w+) \{ get; set; \}', source)
    assert len(props) == len(PANEL) and set(props) == set(PANEL)
    defaults = source.split("if (State == State.SetDefaults)", 1)[1].split("else if (State == State.DataLoaded)", 1)[0]
    expected = settings(DOC)
    for prop in props:
        raw = expected[prop]
        raw = str(raw).lower() if isinstance(raw, bool) else raw
        assert re.search(rf'\b{prop}\s*=\s*{re.escape(raw)}\s*;', defaults), prop
    for prop, value in STRATEGY_DEFAULTS.items():
        assert f"{prop} = {value};" in defaults, prop
    print(f"Source implements all {len(props)} panel defaults and {len(STRATEGY_DEFAULTS)} checked strategy defaults.")
    result = json.loads((ROOT / "RESULT.json").read_text())
    assert result["verdict"] == "exact-candidate"
    for run, directory in zip(result["box_runs"], (DOC, KEY), strict=True):
        actual = settings(directory)
        assert run["class"] == SOURCE.stem
        assert run["instrument"] == actual["textBox"]
        assert run["bar_type"] == actual["PART_editor"]
        assert run["bar_value"] == int(actual["Value"])
        assert run["from"] == actual["From"] and run["to"] == actual["To"]
        assert run["trading_hours"] == actual["TradingHoursInstance"]
        assert run["compare_with"] == str(directory)
    print("Both replay payloads match the permitted Analyzer readbacks.")
    sim = (HERE / "secondary_replay.csv").read_bytes()
    assert hashlib.sha256(sim).hexdigest() == EXPECTED_HASH and sim == (KEY / "trades.csv").read_bytes()
    assert sim.count(b"\r\n") == 78
    assert all((ROOT / name).is_file() for name in ("STATUS.md", "Strategy159Indep.md", "FINDINGS.md"))
    print("Offline CSV matches across all 78 rows and byte-for-byte.")
    print("Native C# compilation and order-fill verification are pending.")


if __name__ == "__main__":
    main()
