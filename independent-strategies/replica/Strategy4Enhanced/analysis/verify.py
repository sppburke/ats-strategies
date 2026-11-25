"""Check the delivered settings, replay result and fixed order test cases."""

import datetime as dt
import hashlib
import json
import re
from pathlib import Path

from entries import RULES, signals
from inputs import ORACLES, SESSION_CLOSE, STOP, TARGET, Bar, visible_meta
from replay import EXIT_RULES, Fill, Position, bracket_fill, exit_on_bar


ROOT = Path(__file__).resolve().parents[1]
CLASS = "Strategy4EnhancedIndep"
SOURCE = ROOT / (CLASS + ".cs")
RESULT = ROOT / "RESULT.json"
HASH_LOG = ROOT / "analysis" / "full_check.txt"
ANALYZER_SOURCE = {
    "MaximumBarsLookBack", "BarsRequiredToTrade", "OrderFillResolution", "IsFillLimitOnTouch",
    "Slippage", "EntriesPerDirection", "EntryHandling", "IsExitOnSessionCloseStrategy",
    "SetOrderQuantity", "TimeInForce", "IncludeCommission",
}
PANEL_NAMES = set("""
    MACDFast MACDSlow MACDSmooth ADXPeriod ADXThreshold AllowLongs AllowShorts
    UseSessionFilter SessionStartTime SessionEndTime UseWeekFilter TradeWeek1 TradeWeek2
    TradeWeek3 TradeWeek4 TradeWeek5 UseStopLoss StopLossTicks UseTakeProfit TakeProfitTicks
    UseTrailingStop TrailActivationTicks TrailStepTicks UseDailyProfitTarget DailyProfitTarget
    UseDailyStopLoss DailyStopLoss UseMaxDailyTrades MaxDailyTrades UseDrawdownLimit MaxDrawdownPercent
""".split())


def check_artifacts():
    result = json.loads(RESULT.read_text())
    source = SOURCE.read_text()
    assert result["classes"] == [CLASS]
    assert f"public class {CLASS} : Strategy" in source and f'Name = "{CLASS}";' in source
    assert "namespace NinjaTrader.NinjaScript.Strategies" in source
    assert source.count("{") == source.count("}")
    assert "Calculate = Calculate.OnBarClose;" in source
    assert "DefaultQuantity = 1;" in source

    properties = re.findall(r"public (?:int|double|DateTime|bool) (\w+) \{ get; set; \}", source)
    assert set(properties) == PANEL_NAMES
    assert source.count("[NinjaScriptProperty]") == len(properties)
    primary = visible_meta(ORACLES["range36"][0])
    defaults = source.split("if (State == State.SetDefaults)", 1)[1].split("else if", 1)[0]
    for name in (PANEL_NAMES | ANALYZER_SOURCE) - {"SessionStartTime", "SessionEndTime"}:
        actual = re.search(rf"\b{name} = ([^;]+);", defaults)[1].rsplit(".", 1)[-1]
        assert str(primary[name]).lower() == actual.lower(), (name, actual, primary[name])
    assert "SessionStartTime = DateTime.Today.AddHours(8).AddMinutes(30);" in defaults
    assert "SessionEndTime = DateTime.Today.AddHours(15);" in defaults
    assert result["primary_oracle"] == str(ORACLES["range36"][0])
    assert [run["compare_with"] for run in result["box_runs"]] == [
        str(entry[0]) for entry in ORACLES.values()
    ]

    for run in result["box_runs"]:
        meta = visible_meta(Path(run["compare_with"]))
        assert run["class"] == CLASS and run["params"] == {}
        assert {key: run[key] for key in ("instrument", "bar_type", "bar_value", "from", "to", "trading_hours")} == {
            "instrument": meta["textBox"],
            "bar_type": meta["PART_editor"],
            "bar_value": int(meta["Value"]),
            "from": meta["From"],
            "to": meta["To"],
            "trading_hours": meta["TradingHoursInstance"],
        }
        assert all(meta[key] == primary[key] for key in PANEL_NAMES | ANALYZER_SOURCE)
    print(f"{len(properties)} panel properties, {len(ANALYZER_SOURCE)} Analyzer assignments, and 3 replay configs verified")

    report = HASH_LOG.read_text()
    result15 = result["local"]
    assert "conditional entry {'raw n': 1238, 'raw hits': 1238, 'pairs': 1237, 'hits': 1237" in report
    assert result15["conditional_entry_exact"] == "1237/1237"
    assert result15["exit_model_exact"] == "1238/1238"
    assert result15["free_running_identical_pct"] == 100.0
    assert result15["recall"] == result15["precision"] == 1.0
    assert result15["net_sim"] == result15["net_oracle"] == -30675
    reference = (ORACLES["minute15"][0] / "trades.csv").read_bytes()
    hash_ = hashlib.sha256(reference).hexdigest()
    assert f"simulated SHA-256 {hash_}" in report
    print(f"15-minute RESULT.json metrics and keyed/reconstructed SHA-256 verified ({hash_})")


def check_order_cases():
    stamp = dt.datetime(2026, 1, 5, 1)
    candidate = EXIT_RULES["X8"]
    position = Position(0, 1, 1000, 1000)

    near_low = Bar(stamp, 1000, 1100, 960, 1000, False)
    near_high = Bar(stamp, 1070, 1085, 950, 1020, False)
    assert bracket_fill(near_low, 0, position, candidate) == Fill(960, STOP)
    assert bracket_fill(near_high, 1, position, candidate) == Fill(1080, TARGET)
    assert bracket_fill(Bar(stamp, 1000, 1080, 970, 1010, False), 0, position, candidate) is None
    assert bracket_fill(Bar(stamp, 1000, 1081, 970, 1010, False), 0, position, candidate) == Fill(1080, TARGET)
    assert bracket_fill(Bar(stamp, 1000, 1010, 950, 980, False), 0, position, candidate) == Fill(958, STOP)
    assert bracket_fill(Bar(stamp, 950, 1010, 940, 980, False), 1, position, candidate) == Fill(948, STOP)
    assert exit_on_bar(Bar(stamp, 1000, 1010, 990, 990, True), 1, position, False, candidate) == Fill(990, SESSION_CLOSE)

    bars = [near_low] * 32
    diff = [-1.0] * 30 + [1.0, 1.0]
    adx = [26.0] * 30 + [27.0, 28.0]
    assert signals(bars, diff, adx, RULES["E1"])[30:] == [1, 0]
    adx[30] = 26.0
    assert signals(bars, diff, adx, RULES["E1"])[30:] == [0, 0]
    print("9 fixed signal and fill cases passed")


if __name__ == "__main__":
    check_artifacts()
    check_order_cases()
