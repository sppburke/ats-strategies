#!/usr/bin/env python3
"""Package all trial scores and confirm the NinjaScript panel defaults by source inspection."""
from ast import literal_eval
import json
from pathlib import Path
import re

from profile_oracles import ORACLES

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CLASS_NAME = "Strategy2EnhancedIndep"
SOURCE = ROOT / f"{CLASS_NAME}.cs"
REPLAY_LOG = HERE / "replay.txt"
RESULT = ROOT / "RESULT.json"
PANEL = {
    "EnableLong": "true",
    "EnableShort": "true",
    "UseHMMFilter": "false",
    "HMMMode": "Strategy2EnhancedRegimeMode.TimeAndVolatility",
    "MinRegimeScore": "0",
    "UseAdaptiveDirection": "false",
    "LongBiasThreshold": "0.55",
    "UseWeekFilter": "false",
    "TradeWeek1": "true",
    "TradeWeek2": "true",
    "TradeWeek3": "true",
    "TradeWeek4": "true",
    "TradeWeek5": "true",
    "UseSessionFilter": "false",
    "SessionStartTime": "DateTime.Today.Add(new TimeSpan(8, 30, 0))",
    "SessionEndTime": "DateTime.Today.Add(new TimeSpan(15, 0, 0))",
    "UseStopLoss": "false",
    "StopLossTicks": "40",
    "UseTakeProfit": "false",
    "TakeProfitTicks": "80",
    "UseTrailingStop": "false",
    "TrailTriggerTicks": "30",
    "TrailStepTicks": "20",
    "UseDailyProfitTarget": "false",
    "DailyProfitTarget": "1000",
    "UseDailyStopLoss": "false",
    "DailyStopLoss": "500",
    "UseMaxDailyTrades": "false",
    "MaxDailyTrades": "10",
    "UseDrawdownLimit": "false",
    "MaxDrawdownPercent": "5",
}
ANALYZER = {
    "Calculate": "Calculate.OnBarClose",
    "BarsRequiredToTrade": "20",
    "MaximumBarsLookBack": "MaximumBarsLookBack.TwoHundredFiftySix",
    "OrderFillResolution": "OrderFillResolution.Standard",
    "IsFillLimitOnTouch": "false",
    "Slippage": "0",
    "IncludeCommission": "false",
    "EntriesPerDirection": "1",
    "EntryHandling": "EntryHandling.AllEntries",
    "IsExitOnSessionCloseStrategy": "true",
    "SetOrderQuantity": "SetOrderQuantity.Strategy",
    "DefaultQuantity": "1",
    "TimeInForce": "TimeInForce.Gtc",
}
BLOCKER = (
    "The task's evidence rules void this handoff because a reference-document preview "
    "exposed an unrelated license fingerprint. The value was unused in the replication."
)


def read_scores():
    scores, primary = [], None
    context, window, label = "", "", ""
    counters = None
    for line in REPLAY_LOG.read_text().splitlines():
        if " SCORING: " in line:
            context, details = line.split(" SCORING: ", 1)
            window = details.split(";", 1)[0]
        if line.startswith("('"):
            variant, options = line.split("; ", 1)
            gate, lag, equality = literal_eval(variant)
            label = f"{context}: {gate}, ADXR lag {lag}, {equality} prior cross; {options}"
        if line.startswith("  conditional next entry "):
            next_entry = re.search(r"next entry ([0-9]+/[0-9]+)", line)[1]
            exit_exact = re.search(r"with price ([0-9]+/[0-9]+)", line)[1]
            counters = [next_entry, exit_exact]
        if line.startswith("  free run:"):
            recall, precision, exact, percentage = re.search(
                r"recall ([\d.]+)%, precision ([\d.]+)%; exact executions ([\d/]+) \(([\d.]+)%\)", line
            ).groups()
            counters.extend([recall, precision, exact, percentage])
        if line.startswith("  net P&L: sim "):
            net_sim, net_oracle = re.search(r"sim (-?[\d.]+); oracle (-?[\d.]+)", line).groups()
            entry, exit_, recall, precision, exact, percentage = counters
            score = (
                f"next entry {entry}, exit including price {exit_}, full trades {exact}, "
                f"recall {recall}%, precision {precision}%, net sim/oracle {net_sim}/{net_oracle}"
            )
            scores.append({"reading": label, "score": score})
            if primary is None:
                primary = {
                    "window": f"{window} Central",
                    "conditional_entry_exact": entry,
                    "exit_model_exact": exit_,
                    "free_running_identical_pct": float(percentage),
                    "recall": float(recall) / 100,
                    "precision": float(precision) / 100,
                    "net_sim": float(net_sim),
                    "net_oracle": float(net_oracle),
                }
    assert len(scores) == 42
    assert primary["conditional_entry_exact"] == "1054/1054"
    assert primary["exit_model_exact"] == "1055/1055"
    assert primary["free_running_identical_pct"] == 100
    return primary, scores


def box_run(which, instrument, date_from):
    return {
        "class": CLASS_NAME,
        "instrument": instrument,
        "bar_type": "Minute",
        "bar_value": 36,
        "from": date_from,
        "to": "11/13/2026",
        "trading_hours": "<Use instrument settings>",
        "params": {},
        "compare_with": str(ORACLES[which].parent),
    }


def verify_source():
    source = SOURCE.read_text()
    assert f"public class {CLASS_NAME} : Strategy" in source
    assert f'Name = "{CLASS_NAME}";' in source
    assert "namespace NinjaTrader.NinjaScript.Strategies" in source
    properties = re.findall(
        r"\[NinjaScriptProperty[^\]]*\](?:\s*\[[^\]]*\])*\s+public \w+ (\w+) \{ get; set; \}", source
    )
    assert set(properties) == set(PANEL), (set(PANEL) - set(properties), set(properties) - set(PANEL))
    assert len(properties) == len(PANEL)
    for key, value in {**PANEL, **ANALYZER}.items():
        assert f"{key} = {value};" in source, (key, value)
    for label in ("LongEntry", "ShortEntry"):
        assert f'"{label}"' in source
    print(f"Static check passed for {len(PANEL)} parameter properties and {len(ANALYZER)} strategy Analyzer defaults.")
    print("Native NT8 compilation is outside this check.")


def main():
    verify_source()
    primary, scores = read_scores()
    result = {
        "base": "Strategy2Enhanced",
        "classes": [CLASS_NAME],
        "verdict": "blocked",
        "primary_oracle": str(ORACLES["primary"].parent),
        "local": primary,
        "box_runs": [
            box_run("primary", "NQ DEC26", "01/01/2019"),
            box_run("secondary", "NQ 12-26", "11/01/2025"),
        ],
        "unresolved": [
            BLOCKER,
            "Native NinjaTrader 8.1.7.2 compilation and keyed-vs-independent Analyzer exports are pending.",
            "The supplied minute series does not cover the primary oracle before 2022-12-11.",
            "Enabled session/week, fixed risk and daily controls are independent interpretations outside oracle coverage.",
            "Learned HMM and adaptive direction, trigger trailing and drawdown are exposed but unavailable when enabled.",
            "Prior-bar equality semantics tied on the measured histories. NinjaScript uses the native one-bar cross calls.",
        ],
        "readings_tried": scores,
    }
    RESULT.write_text(json.dumps(result, indent=2) + "\n")
    print(f"Wrote {RESULT.name} with {len(scores)} trial scores and {len(result['box_runs'])} native replay settings.")


if __name__ == "__main__":
    main()
