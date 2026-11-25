#!/usr/bin/env python3
"""Check source and replay artifact structure before handing it to the native host."""
import ast
import json
import re
from pathlib import Path

from census import LIST, read_trades

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PANEL = {
    "EnableTimeFilter": "true", "StartTime": "123000", "EndTime": "160000",
    "FlattenAtWindowEnd": "true", "Quantity": "1", "Direction": "TradeDir.Both",
    "Maxpnl": "50000000", "Minpnl": "-50000000",
}
STRATEGY_PROPERTIES = {
    "Calculate": "Calculate.OnBarClose",
    "BarsRequiredToTrade": "20",
    "EntriesPerDirection": "1",
    "EntryHandling": "EntryHandling.AllEntries",
    "IsExitOnSessionCloseStrategy": "true",
    "IsFillLimitOnTouch": "false",
    "MaximumBarsLookBack": "MaximumBarsLookBack.TwoHundredFiftySix",
    "OrderFillResolution": "OrderFillResolution.Standard",
    "Slippage": "0",
    "TimeInForce": "TimeInForce.Gtc",
}


def main():
    for file in HERE.glob("*.py"):
        ast.parse(file.read_text(), filename=str(file))
    source = (ROOT / "Strategy115Indep.cs").read_text()
    assert 'Name = "Strategy115Indep";' in source
    assert "class Strategy115Indep : Strategy" in source
    assert "namespace NinjaTrader.NinjaScript.Strategies" in source
    assert source.count("[NinjaScriptProperty]") == len(PANEL)
    for name, default in PANEL.items():
        assert re.search(rf"public \w+ {name} \{{ get; set; \}}", source)
        assert f"{name} = {default};" in source
    for prop, value in STRATEGY_PROPERTIES.items():
        assert f"{prop} = {value};" in source
    assert 'EnterLong(Quantity, "Buy")' in source
    assert 'EnterShort(Quantity, "Sell short")' in source
    assert "IsRising(efficiency)" in source and "PFE(Close, 14, 10)" in source
    assert source.count("{") == source.count("}")

    result = json.loads((ROOT / "RESULT.json").read_text())
    assert result["classes"] == ["Strategy115Indep"]
    assert result["primary_oracle"] == LIST[0].name
    matrix = result["box_runs"]
    assert len(matrix) == 20
    assert {Path(run["compare_with"]) for run in matrix} == set(LIST)
    for run in matrix:
        directory = Path(run["compare_with"])
        rows = read_trades(directory / "trades.csv")
        assert rows[0][0] == "0"
        assert rows[0][1].split()[0] == run["instrument"].split()[0]
        assert run["bar_type"] == "Minute" and run["bar_value"] == 73
        assert run["to"] == "11/13/2026"
        assert run["from"] == ("11/01/2025" if directory == LIST[1] else "01/01/2019")
        assert run["params"] == {}
    assert next(r for r in matrix if r["instrument"].startswith("ZS "))["instrument"] == "ZS 01-27"
    local = result["local"]
    assert local["conditional_entry_exact"] == "1082/1082"
    assert local["exit_model_exact"] == "1082/1083"
    assert local["recall"] == local["precision"] == 1
    assert local["net_oracle"] - local["net_sim"] == 300
    assert len(result["readings_tried"]) == 24
    for file in ("STATUS.md", "FINDINGS.md", "Strategy115Indep.md"):
        assert (ROOT / file).stat().st_size > 0
    print("Python syntax, NinjaScript source structure/defaults and 20 replay configurations verified.")
    print("Native NinjaTrader compilation and replay are pending.")


if __name__ == "__main__":
    main()
