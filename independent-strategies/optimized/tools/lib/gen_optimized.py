"""Generate the Optimized classes from the replica sources (each edit must match exactly once, so a changed replica is
noticed). Output: opt/cs/optimized/Open<Bot>Optimized.cs. Defaults stay the replica's until the search has chosen new ones
(apply_defaults.py writes them in)."""
import os
import re
import sys

S = "/tmp/claude-1000/-mnt-data-ats-strategies/009b0163-9357-4af0-9f3b-29d56c30b290/scratchpad"
NB = "/mnt/data/ninja-bot/Open Source Strategies/NinjaBotAI"
OUT = S + "/opt/cs/optimized"


def sub(s, old, new, count=1):
    n = s.count(old)
    if n != count:
        raise SystemExit(f"expected {count} match(es), found {n}: {old[:90]!r}")
    return s.replace(old, new)


def common(s, bot, base="OpenOptimizedBase"):
    s = s[s.index("#region Using declarations"):]
    s = sub(s, "using NinjaTrader.NinjaScript.Indicators.OpenSourceStrategies;\n",
            "using NinjaTrader.NinjaScript.Indicators.OpenSourceStrategies;\nusing NinjaTrader.NinjaScript.Strategies.OpenSourceStrategies;\n")
    s = sub(s, "namespace NinjaTrader.NinjaScript.Strategies.OpenSourceStrategies", "namespace NinjaTrader.NinjaScript.Strategies.OptimizedStrategies")
    s = sub(s, f"public class Open{bot} : OpenBotBase", f"public class Open{bot}Optimized : {base}")
    s = re.sub(r'Name(\s+)= "Open' + bot + '";', lambda m: f'Name{m.group(1)}= "Open{bot}Optimized";', s, count=1)
    s = re.sub(r'Description(\s+)= "Open-source replica of NinjaBotAI - ' + bot + r'\.";',
               lambda m: f'Description{m.group(1)}= "OPTIMIZED version of the open-source replica of NinjaBotAI - {bot} (not the vendor\'s settings).";', s, count=1)
    assert f'"Open{bot}Optimized"' in s and "OPTIMIZED version" in s
    return s


import textwrap


def para(text, first="// ", rest="// ", width=118):
    """One comment paragraph, wrapped."""
    return "\n".join(textwrap.wrap(" ".join(text.split()), width=width, initial_indent=first, subsequent_indent=rest,
                                   break_long_words=False, break_on_hyphens=False)) + "\n"


def bullet(text):
    return para(text, first="//  - ", rest="//    ")


def head(bot, changes, parity, scaled=True):
    out = para(f"Open{bot}Optimized: OPTIMIZED VERSION of Open{bot}, the open-source replica of the NinjaBotAI - {bot} strategy. "
               f"Written 2026-11-28. It is a different strategy from the replica and from the vendor's original: the entry rules "
               f"are the replica's, unchanged; what differs is listed here.")
    out += "".join(bullet(c) for c in changes)
    out += para(f"With {'Range Scaled off' if scaled else 'Reset Drawdown Each Trade off'}{parity} it places exactly the replica's "
                f"trades for the same settings. The rules themselves are documented in Open Source Strategies/NinjaBotAI/{bot}/Open{bot}.cs.")
    out += para("Clock: all hours are the platform's clock, as in the original. The vendor's defaults are US Eastern; the defaults "
                "here are stated in the Settings section of the README beside this file.")
    return out


def contracts(size=""):
    return f"Contracts: a fixed number of contracts per entry (default 1){size}."


def scaled(what):
    return (f"Range Scaled: with it on, every distance in ticks ({what}) is per 1000 ticks of the average daily range of the last "
            f"Range Lookback sessions, fixed when the trade is entered (see OpenOptimizedBase).")


def trend():
    s = common(open(f"{NB}/Trend/OpenTrend.cs", encoding="utf-8").read(), "Trend")
    s = sub(s, "\t\tprivate int entryCount;\n", "\t\tprivate int entryCount;\n\t\tprivate int stopT, targetT, beTriggerT, bePlusT, trailTriggerT, trailDistanceT;   // this trade's distances (ticks)\n")
    s = sub(s, "\t\t\t\tcontractSize                 = 1;\n", "\t\t\t\tSetOptimizedDefaults();\n")
    s = sub(s, "\t\t\tif (BarsInProgress != 0)\n\t\t\t\treturn;\n\t\t\tint signal = signals.SignalSeries[0];\n",
            "\t\t\tif (BarsInProgress != 0)\n\t\t\t\treturn;\n\t\t\tTrackRange();\n\t\t\tint signal = signals.SignalSeries[0];\n")
    s = sub(s, "\t\t\tbool allowed = MaxTradesPerDay == 0 || entryCount < MaxTradesPerDay;\n",
            "\t\t\tbool allowed = (MaxTradesPerDay == 0 || entryCount < MaxTradesPerDay) && RangeKnown;\n")
    s = sub(s, "\t\t\t\tCloseAtMarket();\n\t\t\t\tEnter(signal, contractSize, StopTicks, TargetTicks);\n\t\t\t\tentryCount++;\n",
            "\t\t\t\tCloseAtMarket();\n\t\t\t\tPrepareTrade();\n\t\t\t\tstopT = Scaled(StopTicks); targetT = Scaled(TargetTicks);\n"
            "\t\t\t\tbeTriggerT = Scaled(BreakEvenTriggerTicks); bePlusT = Scaled(BreakEvenPlusTicks);\n"
            "\t\t\t\ttrailTriggerT = Scaled(TrailTriggerTicks); trailDistanceT = Scaled(TrailDistanceTicks);\n"
            "\t\t\t\tEnter(signal, Contracts, stopT, targetT);\n\t\t\t\tentryCount++;\n")
    s = sub(s, "\t\t\tif (profit >= BreakEvenTriggerTicks)\n\t\t\t{\n\t\t\t\tdouble be = EntryPrice + Side * BreakEvenPlusTicks * TickSize;",
            "\t\t\tif (profit >= beTriggerT)\n\t\t\t{\n\t\t\t\tdouble be = EntryPrice + Side * bePlusT * TickSize;")
    s = sub(s, "\t\t\tif (UseTrailing && profit >= TrailTriggerTicks)\n\t\t\t{\n\t\t\t\tdouble trail = price - Side * TrailDistanceTicks * TickSize;",
            "\t\t\tif (UseTrailing && profit >= trailTriggerT)\n\t\t\t{\n\t\t\t\tdouble trail = price - Side * trailDistanceT * TickSize;")
    s = sub(s, "\t\t[NinjaScriptProperty] [Range(1, int.MaxValue)]\n\t\t[Display(Name = \"PositionSize\", Order = 1, GroupName = \"1. Contracts\")]\n\t\tpublic int contractSize { get; set; }\n\n", "")
    return head("Trend", [contracts(", in place of PositionSize"), scaled("target, stop, break-even trigger and plus, trail trigger and distance")],
                " and the same Contracts as the replica's PositionSize") + s


def momentum():
    s = common(open(f"{NB}/Momentum/OpenMomentum.cs", encoding="utf-8").read(), "Momentum")
    s = sub(s, "\t\tprivate int targetSide;              // side of the trade it closed\n",
            "\t\tprivate int targetSide;              // side of the trade it closed\n"
            "\t\tprivate int beTriggerT, beOffsetT, trailTriggerT, trailDistanceT, trailStepT;   // this trade's distances (ticks)\n")
    s = sub(s, "\t\t\t\tcontractSize                 = 1;\n", "\t\t\t\tSetOptimizedDefaults();\n")
    s = sub(s, "\t\t\tif (BarsInProgress != 0)\n\t\t\t\treturn;\n\t\t\tint signal = signals.SignalSeries[0];\n",
            "\t\t\tif (BarsInProgress != 0)\n\t\t\t\treturn;\n\t\t\tTrackRange();\n\t\t\tint signal = signals.SignalSeries[0];\n")
    s = sub(s, "\t\t\tbool canEnter = MaxTradesPerDay <= 0 || entriesThisSession < MaxTradesPerDay;\n",
            "\t\t\tbool canEnter = (MaxTradesPerDay <= 0 || entriesThisSession < MaxTradesPerDay) && RangeKnown;\n")
    s = sub(s, "\t\t\tif (canEnter && signal != 0 && (position == 0 || reverse))\n\t\t\t\tEnter(signal, contractSize, StopTicks, TargetTicks);\n",
            "\t\t\tif (canEnter && signal != 0 && (position == 0 || reverse))\n\t\t\t{\n\t\t\t\tPrepareTrade();\n"
            "\t\t\t\tbeTriggerT = Scaled(BreakevenTriggerTicks); beOffsetT = Scaled(BreakevenOffsetTicks);\n"
            "\t\t\t\ttrailTriggerT = Scaled(TrailingTriggerTicks); trailDistanceT = Scaled(TrailingDistanceTicks); trailStepT = Scaled(TrailingStepTicks);\n"
            "\t\t\t\tEnter(signal, Contracts, Scaled(StopTicks), Scaled(TargetTicks));\n\t\t\t}\n")
    s = sub(s, "\t\t\tif (EnableTrailing && profit >= TrailingTriggerTicks)\n\t\t\t{\n\t\t\t\tcandidate = favorable - Side * TrailingDistanceTicks * TickSize;\n\t\t\t\tminimumMove = Math.Max(1, TrailingStepTicks);",
            "\t\t\tif (EnableTrailing && profit >= trailTriggerT)\n\t\t\t{\n\t\t\t\tcandidate = favorable - Side * trailDistanceT * TickSize;\n\t\t\t\tminimumMove = Math.Max(1, trailStepT);")
    s = sub(s, "\t\t\telse if (EnableBreakeven && profit >= BreakevenTriggerTicks)\n\t\t\t{\n\t\t\t\tcandidate = EntryPrice + Side * BreakevenOffsetTicks * TickSize;",
            "\t\t\telse if (EnableBreakeven && profit >= beTriggerT)\n\t\t\t{\n\t\t\t\tcandidate = EntryPrice + Side * beOffsetT * TickSize;")
    s = sub(s, "\t\t[NinjaScriptProperty] [Range(1, int.MaxValue)]\n\t\t[Display(Name = \"PositionSize\", Order = 1, GroupName = \"1. Contracts\")]\n\t\tpublic int contractSize { get; set; }\n\n", "")
    return head("Momentum", [contracts(", in place of PositionSize"), scaled("stop, target, break-even trigger and offset, trailing trigger, distance and step")],
                " and the same Contracts as the replica's PositionSize") + s


def impulse():
    s = common(open(f"{NB}/Impulse/OpenImpulse.cs", encoding="utf-8").read(), "Impulse")
    s = sub(s, "\t\tprivate int dayCheckedBar = -1;\n",
            "\t\tprivate int dayCheckedBar = -1;\n\t\tprivate int beTriggerT, beOffsetT, trailTriggerT, trailDistanceT, trailStepT;   // this trade's distances (ticks)\n")
    s = sub(s, "\t\t\t\tStopLossTicks = 205; MaxLossDollars = 1100; TargetFactor = 0.25; MaxTradesPerDay = 0; MaxContracts = 0;\n",
            "\t\t\t\tSetOptimizedDefaults();\n\t\t\t\tStopLossTicks = 205; TargetFactor = 0.25; MaxTradesPerDay = 0;\n")
    s = sub(s, "\t\t\t\tdecimal tickValue = (decimal)Instrument.MasterInstrument.PointValue * (decimal)TickSize;\n"
               "\t\t\t\tdecimal risk = StopLossTicks * tickValue;\n"
               "\t\t\t\tquantity = risk > 0 ? (int)Math.Floor((decimal)MaxLossDollars / risk) : 0;\n"
               "\t\t\t\tdisabled = StopLossTicks <= 0 || quantity <= 0 || (MaxContracts > 0 && quantity > MaxContracts);\n"
               "\t\t\t\ttargetTicks = (int)Math.Floor(StopLossTicks * (decimal)TargetFactor + 0.5m);\n",
            "\t\t\t\tquantity = Contracts;\n\t\t\t\tdisabled = StopLossTicks <= 0;\n")
    s = sub(s, "\t\t\tif (BarsInProgress != 0)\n\t\t\t\treturn;\n\t\t\tint signal = signals.SignalSeries[0];\n",
            "\t\t\tif (BarsInProgress != 0)\n\t\t\t\treturn;\n\t\t\tTrackRange();\n\t\t\tint signal = signals.SignalSeries[0];\n")
    s = sub(s, "\t\t\telse if (inWindow && CurrentBar >= BarsRequiredToTrade && (MaxTradesPerDay == 0 || dailyEntries < MaxTradesPerDay) && signal != 0)\n"
               "\t\t\t{\n\t\t\t\tEnter(signal, quantity, StopLossTicks, targetTicks);\n\t\t\t}\n",
            "\t\t\telse if (inWindow && CurrentBar >= BarsRequiredToTrade && (MaxTradesPerDay == 0 || dailyEntries < MaxTradesPerDay) && signal != 0 && RangeKnown)\n"
            "\t\t\t{\n\t\t\t\tPrepareTrade();\n\t\t\t\tint stop = Scaled(StopLossTicks);\n"
            "\t\t\t\ttargetTicks = (int)Math.Floor(stop * (decimal)TargetFactor + 0.5m);\n"
            "\t\t\t\tbeTriggerT = Scaled(BreakevenTriggerTicks); beOffsetT = Scaled(BreakevenOffsetTicks);\n"
            "\t\t\t\ttrailTriggerT = Scaled(TrailingTriggerTicks); trailDistanceT = Scaled(TrailingDistanceTicks); trailStepT = Scaled(TrailingStepTicks);\n"
            "\t\t\t\tEnter(signal, quantity, stop, targetTicks);\n\t\t\t}\n")
    s = sub(s, "\t\t\tif (EnableTrailing && extreme >= TrailingTriggerTicks)\n", "\t\t\tif (EnableTrailing && extreme >= trailTriggerT)\n")
    s = sub(s, "\t\t\t\tdouble candidate = extreme - TrailingDistanceTicks;\n\t\t\t\tif (newStop < candidate && candidate < close && candidate - newStop >= TrailingStepTicks)",
            "\t\t\t\tdouble candidate = extreme - trailDistanceT;\n\t\t\t\tif (newStop < candidate && candidate < close && candidate - newStop >= trailStepT)")
    s = sub(s, "\t\t\telse if (EnableBreakeven && extreme >= BreakevenTriggerTicks)\n\t\t\t{\n\t\t\t\tdouble candidate = BreakevenOffsetTicks;",
            "\t\t\telse if (EnableBreakeven && extreme >= beTriggerT)\n\t\t\t{\n\t\t\t\tdouble candidate = beOffsetT;")
    s = sub(s, "\t\t[NinjaScriptProperty] [Display(Name = \"Max Loss (dollars)\", Order = 2, GroupName = \"3. Risk Management\")]\n\t\tpublic double MaxLossDollars { get; set; }\n", "")
    s = sub(s, "\t\t[NinjaScriptProperty] [Display(Name = \"Max Contracts (0 = no cap)\", Order = 5, GroupName = \"3. Risk Management\")]\n\t\tpublic int MaxContracts { get; set; }\n", "")
    return head("Impulse", [contracts("; the replica's Max Loss (dollars) sizing and Max Contracts cap are removed"),
                            scaled("stop, and with it the target, break-even trigger and offset, trailing trigger, distance and step")],
                " and Contracts equal to the size the replica computes") + s


def ts4():
    s = common(open(f"{NB}/TS4/OpenTS4.cs", encoding="utf-8").read(), "TS4")
    s = sub(s, "\t\tprivate int dayCheckedBar = -1;\n",
            "\t\tprivate int dayCheckedBar = -1;\n\t\tprivate int beTriggerT, beOffsetT, trailTriggerT, trailDistanceT, trailStepT;   // this trade's distances (ticks)\n")
    s = sub(s, "\t\t\t\tMaxLossDollars = 1100; TargetFactor = 0.25; MaxContracts = 0;\n", "\t\t\t\tSetOptimizedDefaults();\n\t\t\t\tTargetFactor = 0.25;\n")
    s = sub(s, "\t\t\t\tStopLossTicksTime4, MaxLossDollars, TargetFactor, UseEMAFilter, EMAPeriod, reverse);\n",
            "\t\t\t\tStopLossTicksTime4, 1e12, TargetFactor, UseEMAFilter, EMAPeriod, reverse);   // the indicator's own size is not used\n")
    s = sub(s, "\t\t\tif (BarsInProgress != 0)\n\t\t\t\treturn;\n\t\t\tint s = shortSlots.SignalSeries[0];\n",
            "\t\t\tif (BarsInProgress != 0)\n\t\t\t\treturn;\n\t\t\tTrackRange();\n\t\t\tint s = shortSlots.SignalSeries[0];\n")
    s = sub(s, "\t\t\tint contracts = (int)slot.Values[4][0];\n"
               "\t\t\tif (contracts <= 0 || (MaxContracts > 0 && contracts > MaxContracts))\n\t\t\t\treturn;\n"
               "\t\t\tpendingStop = (int)slot.Values[2][0] + (UseProgressiveStop ? (int)winningTicks : 0);\n"
               "\t\t\tpendingTarget = (int)slot.Values[3][0];\n"
               "\t\t\tEnter(direction, contracts, pendingStop, pendingTarget);\n",
            "\t\t\tif (!PrepareTrade())\n\t\t\t\treturn;\n"
            "\t\t\tint slotStop = Scaled((int)slot.Values[2][0]);\n"
            "\t\t\tpendingStop = slotStop + (UseProgressiveStop ? (int)winningTicks : 0);\n"
            "\t\t\t// the target is the slot's stop times Target Factor, rounded half away from zero as the replica's indicator does\n"
            "\t\t\tpendingTarget = RangeScaled ? (int)Math.Round(slotStop * TargetFactor, MidpointRounding.AwayFromZero) : (int)slot.Values[3][0];\n"
            "\t\t\tbeTriggerT = Scaled(BreakevenTriggerTicks); beOffsetT = Scaled(BreakevenOffsetTicks);\n"
            "\t\t\ttrailTriggerT = Scaled(TrailingTriggerTicks); trailDistanceT = Scaled(TrailingDistanceTicks); trailStepT = Scaled(TrailingStepTicks);\n"
            "\t\t\tEnter(direction, Contracts, pendingStop, pendingTarget);\n")
    s = sub(s, "\t\t\tif (EnableBreakeven && extreme >= BreakevenTriggerTicks && BreakevenOffsetTicks < close)\n\t\t\t\tstop = Math.Max(stop, BreakevenOffsetTicks);\n",
            "\t\t\tif (EnableBreakeven && extreme >= beTriggerT && beOffsetT < close)\n\t\t\t\tstop = Math.Max(stop, beOffsetT);\n")
    s = sub(s, "\t\t\tif (EnableTrailing && extreme >= TrailingTriggerTicks)\n\t\t\t{\n\t\t\t\tdouble desired = extreme - TrailingDistanceTicks;\n"
               "\t\t\t\tif (stop < desired && desired < close && desired - stop >= TrailingStepTicks)",
            "\t\t\tif (EnableTrailing && extreme >= trailTriggerT)\n\t\t\t{\n\t\t\t\tdouble desired = extreme - trailDistanceT;\n"
            "\t\t\t\tif (stop < desired && desired < close && desired - stop >= trailStepT)")
    s = sub(s, "\t\t[NinjaScriptProperty] [Display(Name = \"Max Loss (Dollars)\", Order = 5, GroupName = \"2. Risk Management\")] public double MaxLossDollars { get; set; }\n", "")
    s = sub(s, "\t\t[NinjaScriptProperty] [Display(Name = \"Max Contracts (0 = no cap)\", Order = 7, GroupName = \"2. Risk Management\")] public int MaxContracts { get; set; }\n", "")
    return head("TS4", [contracts(" for every slot; the replica's Max Loss (Dollars) sizing, which gave each slot its own size, and its Max Contracts cap are removed"),
                        scaled("the four slot stops, and with them the targets, break-even trigger and offset, trailing trigger, distance and step")],
                " and Contracts equal to the size the replica computes for every slot") + s


def range_():
    s = common(open(f"{NB}/Range/OpenRange.cs", encoding="utf-8").read(), "Range")
    s = sub(s, "\t\tprivate int entriesInSession;\n",
            "\t\tprivate int entriesInSession;\n\t\tprivate int beTriggerT, beOffsetT, trailTriggerT, trailDistanceT, trailStepT;   // this trade's distances (ticks)\n")
    s = sub(s, "\t\t\t\tcontractSize                 = 1;\n", "\t\t\t\tSetOptimizedDefaults();\n")
    s = sub(s, "\t\t\t\tsignals = OpenRangeSignals(false, StartHour, StartMinute, EndHour, EndMinute, SwingPeriod, SwingMultiplier, FilteATR, 0,\n",
            "\t\t\t\t// with Range Scaled on, the ATR filter is applied here (it follows the daily range), not in the indicator\n"
            "\t\t\t\tsignals = OpenRangeSignals(false, StartHour, StartMinute, EndHour, EndMinute, SwingPeriod, SwingMultiplier, RangeScaled ? double.MaxValue : FilteATR, 0,\n")
    s = sub(s, "\t\t\tif (BarsInProgress != 0)\n\t\t\t\treturn;\n\t\t\tint signal = signals.SignalSeries[0];\n",
            "\t\t\tif (BarsInProgress != 0)\n\t\t\t\treturn;\n\t\t\tTrackRange();\n\t\t\tint signal = signals.SignalSeries[0];\n"
            "\t\t\tif (RangeScaled && signal != 0 && (!RangeKnown || signals.Values[5][0] / TickSize > FilteATR * AverageRangeTicks / ReferenceRangeTicks))\n"
            "\t\t\t\tsignal = 0;   // Filter ATR: ticks per 1000 ticks of average daily range\n")
    s = sub(s, "\t\t\tbool inWindow = now >= StartHour * 10000 + StartMinute * 100 && now <= EndHour * 10000 + EndMinute * 100;\n",
            "\t\t\t// a window whose start is after its end runs through midnight (in the replica such a window is never open)\n"
            "\t\t\tbool inWindow = InWindow(now, StartHour * 10000 + StartMinute * 100, EndHour * 10000 + EndMinute * 100);\n")
    s = sub(s, "\t\t\t\tEnter(signal, contractSize, (int)signals.Values[6][0], (int)signals.Values[7][0]);\n",
            "\t\t\t\tPrepareTrade();\n"
            "\t\t\t\tbeTriggerT = Scaled(BreakevenTriggerTicks); beOffsetT = Scaled(BreakevenOffsetTicks);\n"
            "\t\t\t\ttrailTriggerT = Scaled(TrailingTriggerTicks); trailDistanceT = Scaled(TrailingDistanceTicks); trailStepT = Scaled(TrailingStepTicks);\n"
            "\t\t\t\tEnter(signal, Contracts, (int)signals.Values[6][0], (int)signals.Values[7][0]);\n")
    s = sub(s, "\t\t\tif (EnableTrailing && profit >= TrailingTriggerTicks)\n\t\t\t{\n\t\t\t\tcandidate = extremePrice - Side * TrailingDistanceTicks * TickSize;\n\t\t\t\tminimumStep = TrailingStepTicks * TickSize;",
            "\t\t\tif (EnableTrailing && profit >= trailTriggerT)\n\t\t\t{\n\t\t\t\tcandidate = extremePrice - Side * trailDistanceT * TickSize;\n\t\t\t\tminimumStep = trailStepT * TickSize;")
    s = sub(s, "\t\t\telse if (EnableBreakeven && profit >= BreakevenTriggerTicks)\n\t\t\t{\n\t\t\t\tcandidate = EntryPrice + Side * BreakevenOffsetTicks * TickSize;",
            "\t\t\telse if (EnableBreakeven && profit >= beTriggerT)\n\t\t\t{\n\t\t\t\tcandidate = EntryPrice + Side * beOffsetT * TickSize;")
    s = sub(s, "\t\t[NinjaScriptProperty] [Range(1, int.MaxValue)] [Display(Name = \"PositionSize\", Order = 1, GroupName = \"1. Contracts\")]\n\t\tpublic int contractSize { get; set; }\n", "")
    return head("Range", [contracts(", in place of PositionSize"),
                          "A window whose start is after its end runs through midnight (e.g. 23:00-05:00); the replica never opens such a window.",
                          "Range Scaled: with it on, the break-even and trailing distances in ticks are per 1000 ticks of the average daily "
                          "range of the last Range Lookback sessions, fixed when the trade is entered (see OpenOptimizedBase), and Filter ATR "
                          "is read the same way: no entry while the ATR, in ticks, is above Filter ATR per 1000 ticks of average daily range "
                          "(with it off, Filter ATR is in points, as in the replica). Stop and target are ATR multiples, as in the replica, "
                          "and need no scaling."],
                ", the same Contracts as the replica's PositionSize and a window that does not run through midnight") + s


def volatility():
    s = common(open(f"{NB}/Volatility/OpenVolatility.cs", encoding="utf-8").read(), "Volatility", base="OpenBotBase")
    s = sub(s, "\t\t\t\tcontractSize        = 1;\n", "\t\t\t\tContracts           = 1;\n\t\t\t\tResetDrawdownEachTrade = false;\n")
    s = sub(s, "\t\t\t\tEnterWithoutBracket(d, contractSize);\n",
            "\t\t\t\tif (ResetDrawdownEachTrade)\n\t\t\t\t\tbestOpenProfitPercent = lastOpenProfitPercent = 0;\n\t\t\t\tEnterWithoutBracket(d, Contracts);\n")
    s = sub(s, "\t\t[NinjaScriptProperty] [Range(1, int.MaxValue)] [Display(Name = \"PositionSize\", Order = 1, GroupName = \"1. Contracts\")]\n\t\tpublic int contractSize { get; set; }\n",
            "\t\t[NinjaScriptProperty] [Range(1, int.MaxValue)]\n"
            "\t\t[Display(Name = \"Contracts\", Description = \"Contracts per entry (fixed).\", Order = 1, GroupName = \"0. Optimized version\")]\n"
            "\t\tpublic int Contracts { get; set; }\n"
            "\t\t[NinjaScriptProperty]\n"
            "\t\t[Display(Name = \"Reset Drawdown Each Trade\", Description = \"On: the Max Drawdown rule measures each trade against its own best open profit. Off: against the best of any trade since the strategy started, as in the original.\", Order = 2, GroupName = \"0. Optimized version\")]\n"
            "\t\tpublic bool ResetDrawdownEachTrade { get; set; }\n")
    s = sub(s, "[Display(Name = \"Max Drawdown\", Order = 4, GroupName = \"4. Exits\")] public int MaxDrawdown { get; set; }",
            "[Display(Name = \"Max Drawdown (percentage points)\", Order = 4, GroupName = \"4. Exits\")] public double MaxDrawdown { get; set; }")
    return head("Volatility", [contracts(", in place of PositionSize"),
                               "Reset Drawdown Each Trade: the original's Max Drawdown rule compares the open profit (percent of the fill) with "
                               "the best value of ANY trade since the strategy was started, so its effect depends on when the strategy was "
                               "switched on. With this on, each trade is measured against its own best value. Max Drawdown accepts fractions "
                               "(percentage points); 100 switches the rule off.",
                               "No distance of this strategy is in ticks (its exits are ATR multiples, a bar count and the drawdown rule), so "
                               "there is no Range Scaled setting."],
                " and the same Contracts as the replica's PositionSize", scaled=False) + s


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for bot, fn in (("Trend", trend), ("Momentum", momentum), ("Impulse", impulse), ("TS4", ts4), ("Range", range_), ("Volatility", volatility)):
        text = fn()
        with open(f"{OUT}/Open{bot}Optimized.cs", "w", encoding="utf-8", newline="\r\n") as fh:
            fh.write(text)
        print(f"Open{bot}Optimized.cs: {len(text.splitlines())} lines")
