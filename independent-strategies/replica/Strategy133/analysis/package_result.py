"""Validate exposed settings and assemble the machine-readable audit result."""
from ast import literal_eval
from collections import defaultdict
import json
from pathlib import Path
import re

from common import DOC, KEY

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SOURCE = ROOT / "Strategy133Indep.cs"
RESULT = ROOT / "RESULT.json"
PANEL = """
Direction=Strategy133Direction.Both BollingerPeriod=20 BollingerStdDev=1.5 BandwidthLookback=100
IceThresholdPct=100 UseKeltnerSqueeze=false KeltnerPeriod=20 KeltnerMultiplier=1.5 IceMinBars=1
UseKeltnerUpper=false UseKeltnerLower=false UseRSIFilter=false RSIPeriod=14 RSIOverbought=70
RSIOversold=30 UseDailyBias=false UseFrostDepth=false FrostATRPeriod=14 FrostThreshold=35 UseSonar=false
SonarLookback=20 SonarMinPings=2 UseIceIntegrity=false IntegrityLookback=8 UseWickFilter=false
MinWickPct=40 TradingStartTime=2145 TradingEndTime=0 FlattenTime=1500 UseSeasonalFilter=false
SeasonalThresholdPct=40 OrderQuantity=1 LimitOffsetTicks=4 ReentryBars=2 StopOffsetTicks=16
Target1Pct=40 UseMidBandExit=true UseTrailOnRunner=false TrailStopTicks=16 MaxDailyLoss=0 MaxDailyTrades=0
ShowIceBackground=true ShowHoleMarkers=true ShowFillArrows=true ShowBollingerBands=true EnableAlerts=true
"""
ANALYZER = """
Calculate=Calculate.OnBarClose BarsRequiredToTrade=50 EntriesPerDirection=1 EntryHandling=EntryHandling.AllEntries
IsExitOnSessionCloseStrategy=true IsFillLimitOnTouch=false
MaximumBarsLookBack=MaximumBarsLookBack.TwoHundredFiftySix OrderFillResolution=OrderFillResolution.Standard
Slippage=0 TimeInForce=TimeInForce.Gtc DefaultQuantity=1 SetOrderQuantity=SetOrderQuantity.Strategy
IncludeCommission=false
"""
WINDOWS = {"tick": "08/13/2026–11/13/2026", "minute": "11/01/2025–11/13/2026"}
COUNTS = {"tick": 2414, "minute": 10225}


def check_source():
    source = SOURCE.read_text()
    defaults = source.split('if (State == State.SetDefaults)', 1)[1].split('else if (State == State.Configure)', 1)[0]
    properties = re.findall(
        r'\[NinjaScriptProperty\]\s+(?:\[Range\([^\n]+\)\]\s+)?'
        r'\[Display\(Name = "(\w+)"[^\n]+\)\]\s+public \w+ (\w+) \{ get; set; \}', source
    )
    expected = dict(item.split("=") for item in PANEL.split())
    assert len(properties) == len(expected) and all(label == name for label, name in properties)
    assert {name for label, name in properties} == set(expected)
    for name, value in dict(expected, **dict(item.split("=") for item in ANALYZER.split())).items():
        assert re.search(rf"\b{name} = {re.escape(value)};", defaults), (name, value)
    assert 'namespace NinjaTrader.NinjaScript.Strategies' in source
    assert 'public class Strategy133Indep : Strategy' in source
    assert 'Name = "Strategy133Indep";' in defaults
    assert source.count("{") == source.count("}")
    for label in ("IceLong", "IceShort", "MidBandExit", "Flatten"):
        assert f'"{label}"' in source
    print(f"Static source check passed for {len(properties)} parameter defaults, "
          f"{len(ANALYZER.split())} Analyzer/API defaults, class and signal labels.")


def collect_readings():
    observations = defaultdict(dict)
    for file in ("entries", "exits", "refine", "state", "conflicts", "overlap", "replay"):
        dataset = "tick"
        for line in (HERE / f"{file}.txt").read_text().splitlines():
            if line.startswith(("Oracle count ", "oracle count ")):
                dataset = "minute" if "10225" in line else "tick"
                continue
            name, score = None, None
            if file == "entries" and line.startswith(("base ", "width, life, priority ", "cooldown, gate ")):
                name, _, tail = line.partition(" {")
                score = literal_eval("{" + tail.split("}", 1)[0] + "}").get("entry exact", 0)
            elif file == "exits" and line.startswith("changes "):
                name, _, raw = line.partition(" score ")
                score = literal_eval(raw)["exact"]
            elif file == "refine" and line.startswith(("seconds ", "strict ", "minute ", "exit gap, priority ")):
                name, _, tail = line.partition(" {")
                score = literal_eval("{" + tail.split("}", 1)[0] + "}").get("exact", 0)
            elif file == "refine" and line.startswith("excursions "):
                name, _, tail = line.partition(" {")
                values = literal_eval("{" + tail)
                score = (f"{values['both']}/{COUNTS[dataset]} both fields exact, "
                         f"MAE {values['mae']}, MFE {values['mfe']}")
            elif file == "state" and " {'exact':" in line and not line.startswith("miss "):
                name, _, raw = line.partition(" {")
                score = literal_eval("{" + raw)["exact"]
            elif file == "conflicts" and line.startswith("conflict "):
                name, numerator, _, _ = line.rsplit(maxsplit=3)
                score = int(numerator)
            elif file == "overlap" and " {'exact':" in line:
                name, _, raw = line.partition(" {")
                score = literal_eval("{" + raw)["exact"]
            elif file == "replay" and " {'sim_count':" in line:
                lead, _, raw = line.partition(" {")
                dataset, name = lead.split(" ", 1)
                m = literal_eval("{" + raw)
                score = (f"{m['identical']}/{m['oracle_count']} rows, {m['sim_count']} simulated, "
                         f"{m['precision']:.6%} precision, net {m['net_sim']:+d}, byte identical={m['byte_identical']}")
            if name is not None:
                observations[f"{file}: {name}"][dataset] = score
    readings = []
    for name, scores in observations.items():
        values = [
            f"{dataset} {score}/{COUNTS[dataset]}" if isinstance(score, int) else f"{dataset} {score}"
            for dataset, score in scores.items()
        ]
        readings.append({"reading": name, "score": "; ".join(values)})
    return readings


def box_run(instrument, bar_type, bar_value, start, oracle):
    return {
        "class": "Strategy133Indep", "instrument": instrument, "bar_type": bar_type, "bar_value": bar_value,
        "from": start, "to": "11/13/2026", "trading_hours": "<Use instrument settings>",
        "params": {}, "compare_with": str(oracle),
    }


def summary(dataset, metrics):
    return {
        "window": WINDOWS[dataset], "conditional_entry_exact": metrics["conditional_entry_exact"],
        "exit_model_exact": metrics["exit_model_exact"], "free_running_identical_pct": metrics["identical_pct"],
        "recall": metrics["recall"], "precision": metrics["precision"], "net_sim": metrics["net_sim"],
        "net_oracle": metrics["net_oracle"], "sim_trades": metrics["sim_count"],
        "oracle_trades": metrics["oracle_count"], "sha256": metrics["sha_sim"],
        "byte_identical": metrics["byte_identical"],
    }


def main():
    check_source()
    metrics = json.loads((HERE / "replay_metrics.json").read_text())
    assert all(value["byte_identical"] and value["precision"] == value["recall"] == 1 for value in metrics.values())
    readings = collect_readings()
    assert len(readings) > 200
    assert all(item["score"] for item in readings)
    result = {
        "base": "Strategy133",
        "classes": ["Strategy133_Enhanced_LIC"],
        "verdict": "blocked",
        "technical_verdict": "exact-candidate",
        "primary_oracle": str(DOC),
        "local": summary("tick", metrics["tick"]),
        "secondary_local": summary("minute", metrics["minute"]),
        "box_runs": [
            box_run("NQ DEC26", "Tick", 150, "08/13/2026", DOC),
            box_run("NQ 12-26", "Minute", 1, "11/01/2025", KEY),
        ],
        "unresolved": [
            "Clean-room acceptance is blocked because an archive documentation excerpt exposed a historical license-related fingerprint in tool output. Analysis and deliverables exclude it.",
            "Native NinjaTrader 8.1.7.2 compilation and native trade export comparison remain unverified.",
            "The inactive filters, runner trailing, non-default ReentryBars, original live order type and exact non-default ice bandwidth calculation are unverified.",
        ],
        "readings_tried": readings,
    }
    RESULT.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    print(f"Packaged {len(readings)} distinct scored comparisons and both box runs.")


if __name__ == "__main__":
    main()
