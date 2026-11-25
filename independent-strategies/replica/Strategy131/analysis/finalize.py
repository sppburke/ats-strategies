#!/usr/bin/env python3
"""Verify selected replay, export detailed comparisons, and assemble RESULT.json."""

import csv
import json
import re
from bisect import bisect_left
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path

from minute_data import (ENTRY_NAMES, POINT_VALUE, REV_NAMES, WARMUP, in_window, indicators, load_bars)
from profile_oracle import PRIMARY, RUNS, SECONDARY, load_trades
from replay import (KEY_START, EntryReading, ExitReading, compile_choices, entry_scores, exit_scores,
                    gate_level, session_last, simulate, summarize_sim)

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SOURCE = ROOT / "Strategy131Indep.cs"
RESULT = ROOT / "RESULT.json"
MODEL = HERE / "best_replay.json"
PRIMARY_FROM = "01/01/2019"
SECONDARY_FROM = "11/01/2025"
TO = "11/13/2026"
TH = "<Use instrument settings>"
PANEL = {
    "EnableTimeFilter": "true", "StartTime": "213000", "EndTime": "13000",
    "FlattenAtWindowEnd": "true", "Quantity": "1", "Direction": "Strategy131Direction.Both",
    "InitialStopTicks": "200", "TrailTriggerTicks": "200", "TrailDistanceTicks": "200",
    "ForcePeriod": "14", "MacdFast": "12", "MacdSlow": "26", "MacdSignal": "9",
    "AdxPeriod": "14", "AdxThreshold": "30", "RequireOppositeDelta": "true",
}
ANALYZER = {
    "Calculate": "Calculate.OnBarClose",
    "EntriesPerDirection": "1",
    "EntryHandling": "EntryHandling.AllEntries",
    "IsExitOnSessionCloseStrategy": "true",
    "IsFillLimitOnTouch": "false",
    "MaximumBarsLookBack": "MaximumBarsLookBack.TwoHundredFiftySix",
    "OrderFillResolution": "OrderFillResolution.Standard",
    "Slippage": "0",
    "TimeInForce": "TimeInForce.Gtc",
    "BarsRequiredToTrade": "40",
}


def validate_source_defaults():
    code = SOURCE.read_text()
    assert "namespace NinjaTrader.NinjaScript.Strategies" in code
    assert "public class Strategy131Indep : Strategy" in code
    assert 'Name = "Strategy131Indep";' in code
    assert code.count("[NinjaScriptProperty]") == len(PANEL)
    for name, value in PANEL.items():
        assert re.search(r"\[NinjaScriptProperty\][^{}]*public \w+ " + name + r" \{ get; set; \}", code), name
    for name, value in {**PANEL, **ANALYZER}.items():
        assert f"{name} = {value};" in code, (name, value)
    for value in (*ENTRY_NAMES.values(), *REV_NAMES.values()):
        assert f'"{value}"' in code, value
    print("NinjaScript static checks: class, name, namespace, 16 panel properties and defaults, "
          "10 Analyzer defaults and all four observed signal names.")


def validate_window():
    start = datetime(2026, 9, 29, 21, 30)
    step = timedelta(minutes=5)
    assert not in_window(start - step) and in_window(start) and in_window(start + step)
    assert in_window(datetime(2026, 9, 30, 0, 0))
    assert in_window(datetime(2026, 9, 30, 1, 25))
    assert not in_window(datetime(2026, 9, 30, 1, 30))
    for offset, expected in ((0, 1), (1, 2), (2, 3)):
        close = start + offset * step
        assert gate_level(close, close - step, close - 2 * step) == expected
    assert gate_level(start, start - 2 * step, start - 3 * step) == 0
    print("Minute replay window checks: start inclusion, one carried transition, midnight, end "
          "exclusion and discontinuous input.")


def read_csv(name):
    with (HERE / name).open(newline="") as file:
        return list(csv.DictReader(file))


def compare(sim, oracle, label):
    reference = {t.entry_id: t for t in oracle}
    simulated = {(t.entry, t.direction): t for t in sim}
    result = []
    for identity in sorted(reference.keys() | simulated.keys()):
        keyed = reference.get(identity)
        candidate = simulated.get(identity)
        if keyed is None:
            status = "extra"
        elif candidate is None:
            status = "missed"
        else:
            status = "exact" if (
                candidate.exit, candidate.entry_price, candidate.exit_price, candidate.exit_name,
                candidate.mae, candidate.mfe, 1, 0.0, ENTRY_NAMES[candidate.direction]
            ) == (
                keyed.exit, keyed.entry_price, keyed.exit_price, keyed.exit_name,
                keyed.mae, keyed.mfe, keyed.quantity, keyed.commission, keyed.entry_name
            ) else "different"
        pnl = ((candidate.exit_price - candidate.entry_price) * candidate.direction * POINT_VALUE
               if candidate else "")
        result.append((label, *identity, status,
                       keyed.idx if keyed else "", keyed.exit if keyed else "",
                       candidate.exit if candidate else "", keyed.pnl if keyed else "", pnl))
    return result


def box_run(instrument, start, oracle):
    return {"class": "Strategy131Indep", "instrument": instrument, "bar_type": "Minute",
            "bar_value": 5, "from": start, "to": TO, "trading_hours": TH,
            "params": {}, "compare_with": str(RUNS / oracle)}


def all_readings():
    entries = [
        dict(reading=f"Entry {r['gate']} / {r['trend']} / lag {r['lag']} / delta {r['delta']}",
             score=f"conditional {r['conditional']}/39, qualified {r['qualified']}/40, "
                   f"matched core trades {r['core']}/40, {r['simulated']} simulated")
        for r in read_csv("entry_readings.csv")
    ]
    exits = [
        dict(reading=f"Exit {r['rule']} / lag {r['lag']} / stop {r['stop_base']} / trail {r['trail_base']}",
             score=f"exact {r['exact']}/40, with excursions {r['excursions']}/40")
        for r in read_csv("exit_readings.csv")
    ]
    refinements = [
        dict(reading=f"Refinement {r['force']} Force / {r['filter']}",
             score=f"conditional {r['conditional']}/39, qualified {r['qualified']}/40, "
                   f"forced exits {r['exit_exact']}/40, matched core trades {r['core']}/40, "
                   f"{r['simulated']} simulated")
        for r in read_csv("refine_readings.csv")
    ]
    return entries + exits + refinements


def main():
    validate_source_defaults()
    validate_window()
    chosen = json.loads(MODEL.read_text())
    entry = EntryReading(**chosen["entry"])
    exit_model = ExitReading(**chosen["exit"])
    bars = load_bars()
    stats = indicators(bars)
    stamps = [b.stamp for b in bars]
    index = {t: i for i, t in enumerate(stamps)}
    lasts = session_last(bars)
    local = [t for t in load_trades(PRIMARY) if index.get(t.entry, 0) > WARMUP and t.exit in index]
    secondary = load_trades(SECONDARY)
    secondary_start = bisect_left(stamps, KEY_START) + WARMUP
    levels = [gate_level(b.stamp, bars[i - 1].stamp, bars[i - 2].stamp)
              if i >= WARMUP and i + 1 < len(bars) and i not in lasts else 0
              for i, b in enumerate(bars)]
    potential = compile_choices(stats, levels, [entry])[entry]
    p_cond, p_qualified = entry_scores(potential, local, index, WARMUP)
    s_cond, s_qualified = entry_scores(potential, secondary, index, secondary_start)
    p_exits = exit_scores(exit_model, bars, stats, lasts, local, index)
    s_exits = exit_scores(exit_model, bars, stats, lasts, secondary, index)
    p_sim = simulate(potential, exit_model, bars, stats, lasts, WARMUP)
    s_sim = simulate(potential, exit_model, bars, stats, lasts, secondary_start)
    p = summarize_sim(p_sim, local)
    s = summarize_sim(s_sim, secondary)
    assert all(chosen["primary"][key] == value for key, value in p.items())
    assert p_exits == chosen["exit_scores"] and s == chosen["secondary"]
    assert p["core"] == p["exact_with_excursions"] and s["core"] == s["exact_with_excursions"]
    assert all(t.commission == 0 and t.mode == "Backtest" and
               t.points == (t.exit_price - t.entry_price) * t.direction
               and t.pnl == t.points * POINT_VALUE * t.quantity for t in local + secondary)
    ledger = compare(p_sim, local, "primary") + compare(s_sim, secondary, "secondary")
    with (HERE / "comparison_ledger.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(("run", "entry", "side", "status", "oracle_trade_idx",
                         "oracle_exit", "replay_exit", "oracle_pnl", "replay_pnl"))
        writer.writerows(ledger)
    print("Raw bar window:", stamps[0], "through", stamps[-1])
    print("First scored bar after seed allowance:", stamps[WARMUP])
    print("Primary:", p)
    print("Primary entry conditional, qualified, forced exits:", p_cond, p_qualified, p_exits)
    print("Primary exit labels:", dict(Counter(t.exit_name for t in p_sim)))
    print("Secondary:", s)
    print("Secondary entry conditional, qualified, forced exits:", s_cond, s_qualified, s_exits)
    print("Covered oracle misses:", [r for r in ledger if r[3] in ("missed", "different")])
    for label, subset in (("before shorter run", [t for t in local if t.entry < KEY_START]),
                          ("within shorter run", [t for t in local if t.entry >= KEY_START])):
        observed = summarize_sim([t for t in p_sim if (t.entry < KEY_START) ==
                                  (label == "before shorter run")], subset)
        print(label + ":", observed)

    readings = all_readings()
    output = dict(
        base="Strategy131",
        classes=["Strategy131_Enhanced_LIC"],
        verdict="partial",
        primary_oracle=str(RUNS / PRIMARY),
        local=dict(
            window=f"{stamps[0]} through {stamps[-1]} Central (scored from {stamps[WARMUP]})",
            conditional_entry_exact=f"{p_cond}/{len(local) - 1}",
            exit_model_exact=f"{p_exits['exact']}/{len(local)}",
            free_running_identical_pct=100 * p["exact_with_excursions"] / len(local),
            recall=p["recall"], precision=p["precision"], net_sim=p["net_sim"], net_oracle=p["net_oracle"],
        ),
        box_runs=[box_run("NQ DEC26", PRIMARY_FROM, PRIMARY),
                  box_run("NQ 12-26", SECONDARY_FROM, SECONDARY)],
        unresolved=[
            "The published entry formula and exact Minute-series gate are withheld. "
            "All 40 local keyed entries qualified under the chosen reading, but 32 simulated trades "
            "were extra and an earlier entry displaced one keyed entry.",
            "The July deployment uses five-minute Order Flow Volumetric bars. Minute OHLCV cannot "
            "reconstruct bid/ask delta, and the two oracles do not identify the keyed Minute fallback "
            "or the timing of the keyed delta check.",
            "The 200-tick initial stop, trailing trigger and distance, and the window flatten remain "
            "unidentified from oracle exits. The class uses fill-based risk, a close-based trail and "
            "an end-exclusive window. Native compilation, historical replay, and 2019 to 2022 comparison are pending.",
            "An unrelated fingerprint was printed in a prior-strategy archive documentation excerpt. "
            "It played no part in this analysis. See the source-handling note in FINDINGS.md.",
        ],
        readings_tried=readings,
    )
    RESULT.write_text(json.dumps(output, indent=2) + "\n")
    print(f"Wrote RESULT.json with {len(readings)} scored readings and both Analyzer run recipes.")


if __name__ == "__main__":
    main()
