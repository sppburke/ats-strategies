"""Stage-one Strategy Analyzer grids and trade-list parity inputs for ATS replicas.

Use the same parity dictionary for the replica and Optimized class, with matching
instrument, Central clock, reference series, dates, trading hours and fill settings.
Set the Analyzer strategy order quantity to one, including for the June 120a
and February 3 Enhanced entries that use the platform quantity.

stage1["NQ"] and stage1["ES"] are directly usable with mkqueue.specs. Each
includes all original settings, so the DateTime fields and the empty calendar
string are sent exactly as the runner requires. Omitted new settings use
SetDefaults. Run the same grid once per minute interval in bar_values.
stage1_grid also supplies the corresponding MES or MNQ grid in one contract.

BarsRequiredToTrade and ExitOnSessionCloseSeconds remain native strategy inputs.
The new properties cover literals in the strategy logic. ATR multiples transfer
between instruments, while the ES grids use roughly one fifth of NQ's fixed
price/tick distances, subject to the original property and tick-size limits.
"""

import json
from copy import deepcopy
from pathlib import Path

from ats_grids import ATS, PARSER_BLOCKED


_PLANS = {
    "115": {
        "new_settings": {"PfePeriod": 14, "PfeSmooth": 10},
        "bar_values": [45, 60, 73, 90, 120],
        "grid": {
            "StartTime": [23000, 43000, 63000, 83000, 103000, 123000, 143000, 163000, 183000, 203000, 223000],
            "EndTime": [0, 40000, 80000, 120000, 160000, 200000],
            "FlattenAtWindowEnd": [False, True],
            "PfePeriod": [8, 14, 20],
            "PfeSmooth": [6, 10, 14],
        },
        "es": {},
        "notes": (
            "Use the unlettered 73-minute deployment and its 12:30–16:00 Central window. The panel supplies the "
            "other reference settings (Strategy115Indep.md, lines 34–36). Keep quantity one, both directions and "
            "the effectively neutral ±$50M lifetime caps. The two-hour start and four-hour end steps cover "
            "intraday and overnight windows, including the reference, with both flatten choices. PfePeriod changes "
            "the PFE lookback and PfeSmooth changes its smoothing. Each uses three equally spaced lengths around "
            "the replica value to test a faster or slower response. Five minute-bar periods span 45 to 120 minutes."
        ),
    },
    "134": {
        "new_settings": {"PriorCloseBarsAgo": 1},
        "bar_values": [21, 27, 34, 44, 56],
        "grid": {
            "StartTime": [23000, 53000, 83000, 113000, 143000, 173000, 203000, 233000],
            "EndTime": [4500, 24500, 44500, 64500, 84500, 104500, 124500, 144500, 164500, 184500, 204500, 224500],
            "FlattenAtWindowEnd": [False, True],
            "SwingStrength": [3, 5, 7],
            "PriorCloseBarsAgo": [1, 2],
        },
        "es": {},
        "notes": (
            "The unlettered deployment uses one contract, both directions and 17:30–22:45 Central on 34-minute "
            "bars (Strategy134Indep.cs, lines 5–6). Three-hour start and two-hour end steps cover daytime and "
            "overnight windows with both flatten choices. Swing strengths 3, 5 and 7 bracket the reference pivot "
            "width. PriorCloseBarsAgo compares the close one or two bars earlier to the same current swing level, "
            "with the identical offset in the history guard. One is the shortest previous-close lookback. "
            "The five bar periods span 21 to 56 minutes. Exits use the swing level or window boundary."
        ),
    },
    "2 Enhanced": {
        "new_settings": {"MACDFast": 12, "MACDSlow": 26, "MACDSmooth": 9, "ADXPeriod": 14,
                         "ADXRLag": 10, "CrossoverBars": 1, "MacdSignalOffset": 0.0},
        "bar_values": [24, 36, 48, 60],
        "grid": {
            "UseSessionFilter": [False, True],
            "UseStopLoss": True, "StopLossTicks": [40, 160, 280],
            "UseTakeProfit": True, "TakeProfitTicks": [80, 320, 560],
            "UseMaxDailyTrades": True, "MaxDailyTrades": [1, 3, 5],
            "MACDFast": [7, 12, 17], "ADXPeriod": [9, 14, 19], "ADXRLag": [6, 10, 14],
        },
        "es": {"StopLossTicks": [8, 32, 56], "TakeProfitTicks": [16, 64, 112],
               "TrailTriggerTicks": 6, "TrailStepTicks": 4},
        "notes": (
            "The January starting setup disables the filters. The two reference replays used 36-minute NQ bars "
            "(/mnt/data/ats-strategies/independent-strategies/Strategy2EnhancedIndep.md:47). "
            "Stage one compares unrestricted entries with 08:30–15:00 Central. Both directions, one contract, "
            "and disabled HMM, adaptive direction, trailing and drawdown match the supported configuration. "
            "Both currency gates are off. The grids retain the endpoints and midpoint of the earlier tick "
            "brackets and test one, three or five entries per day. ES tick distances are one fifth of NQ. "
            "The fast MACD length, shared ADX smoothing period and ADXR lag each take three values around "
            "the replica length. Using one ADXPeriod keeps ADXR based on the same ADX as its crossover input. "
            "MACDSlow, MACDSmooth, the one-bar crossover and the zero MACD histogram boundary stay at their "
            "replica values to fit the budget. Four bar periods test the 36-minute reference across 24–60 minutes."
        ),
    },
    "159": {
        "new_settings": {
            "RSISmooth": 3,
            "MACDFast": 12,
            "MACDSlow": 26,
            "MACDSmooth": 9,
            "MomentumLevel": 0.0,
            "ConfirmationBars": 3,
            "TrendThreshold": 0.60,
            "NoTradeZoneRatio": 0.30,
            "BullishRSIThreshold": 65,
            "BearishRSIThreshold": 35,
            "ExtremeRSIHigh": 90,
            "ExtremeRSILow": 10,
            "MixedPredictiveThreshold": 10.0,
            "MixedRSIOffset": 10,
            "NonPositiveProfitFactor": 0.1,
            "NoLossProfitFactor": 10.0,
            "EmptyProfitFactor": 1.0,
            "RangeSizeFactor": 0.5,
            "HighVolatilitySizeFactor": 0.5,
            "ExtremeRSISizeFactor": 0.5,
        },
        "bar_values": [5, 8],
        "grid": {
            "ShowOutputPanel": False,
            "StartTime": [20000, 83000],
            "EndTime": [50000, 150000],
            "FlattenAtWindowEnd": [False, True],
            "ATRStopMultiplierRange": [3, 5, 7],
            "ATRStopMultiplierTrend": [3, 5, 7],
            "MACDFast": [7, 12, 17],
            "MixedRSIOffset": [6, 10, 14],
        },
        "es": {"VolatilityThreshold": 3.6},
        "notes": (
            "The 5-minute series comes from the replica audit. The author's live interval was unpublished. "
            "Set both the base and maximum size to one, including in parity. Cross the audited 02:00–05:00 CT "
            "and cash 08:30–15:00 CT endpoints with both flatten modes. "
            "The wraparound combinations use the replica's existing window logic. Widen or tighten each "
            "playbook's five-ATR stop by two ATRs. Vary the MACD fast length (7/12/17 bars) for trend "
            "responsiveness and the Mixed range playbook's RSI allowance (6/10/14 points) for entry selectivity. "
            "The 5- and 8-minute series compare signal cadence within the short-bar budget. Hold the MACD slow "
            "length, smoothing and centerline, RSI smoothing, regime thresholds and confirmation count, range "
            "exclusion width, extreme RSI levels, predictive gate and adaptive profit-factor replacements "
            "at replica defaults so their interactions do not consume the stage-one budget. The three size "
            "multipliers cannot change size with the floor and cap both at one. Scale the existing 18-point "
            "volatility threshold to 3.6 points on ES. ATR multiples are dimensionless."
        ),
    },
    "5 Enhanced": {
        "new_settings": {"ExitCrossoverBars": 1, "MinimumTrailGapTicks": 1},
        "bar_values": [22, 33, 44],
        "grid": {
            "SessionStartTime": [23000, 73000, 123000], "SessionEndTime": [100000, 140000, 180000],
            "UseStopLoss": [False, True], "StopLossTicks": [40, 160],
            "UseTakeProfit": [False, True], "TakeProfitTicks": [80, 320],
            "UseTrailingStop": [False, True], "UseMaxDailyTrades": [False, True], "MaxDailyTrades": 1,
            "ExitCrossoverBars": [1, 2, 3],
        },
        "es": {"StopLossTicks": [8, 32], "TakeProfitTicks": [16, 64],
               "TrailActivationTicks": 6, "TrailStepTicks": 2},
        "notes": (
            "The 33-minute reference uses the June 07:30–14:00 Central session and no brackets "
            "(/mnt/data/ats-strategies/content/strategy-descriptions/2026-06-11-automated-trading-strategies-4-enhanced/index.md:86,252). "
            "Starts five hours apart and ends four hours apart include that window and earlier, later or "
            "cross-midnight variants. Entries use one contract. Compare no daily cap with a single entry, "
            "both brackets individually on/off at narrow and wide distances, and trailing on/off. "
            "ES brackets and trailing distances are one fifth of NQ, with a one-tick minimum admissible "
            "trail gap on both instruments. Currency and drawdown gates stay off. The MACD exit tests the "
            "last one to three bars, including the original single-bar cross. The equal-spaced 22-, 33- "
            "and 44-minute charts compare faster and slower decisions."
        ),
    },
    "130": {
        "new_settings": {"CrossoverLookbackBars": 1, "SessionStartSecond": 0, "SessionEndSecond": 0},
        "bar_values": [3, 5],
        "grid": {
            "SessionStartHour": [2, 7, 12], "SessionEndHour": [13, 19],
            "StopLossTicks": [25, 50, 75], "TrailActivationTicks": [50, 100], "TrailDistanceTicks": [30, 60],
            "DailyLossFloorTicks": [50, 100], "DailyProfitCeilingTicks": [100, 200],
            "CrossoverLookbackBars": [1, 2],
        },
        "es": {
            "StopLossTicks": [5, 10, 15], "TrailActivationTicks": [10, 20], "TrailDistanceTicks": [6, 12],
            "DailyLossFloorTicks": [10, 20], "DailyProfitCeilingTicks": [20, 40], "MACDThreshold": 0.4,
        },
        "notes": (
            "The author used 1,000-tick bars. Three minutes samples a finer series alongside the five-minute audit. "
            "02:00, 07:00 and the reference noon start all precede the 13:30 or 19:30 end. Both new clock-second "
            "inputs stay at zero for whole-minute bars. The crossover compares the current MACD/signal relation "
            "with one or two bars back, the smallest positive lookbacks. Stops span half to one-and-a-half times "
            "the reference, while activation and trail distance test half or full width. Both daily limits count realized "
            "ticks at one contract and test one or two times the reference. ES uses one fifth of NQ's tick distances "
            "and point-valued MACD threshold, including the tick-based daily limits. Use the same distances on "
            "the corresponding micros."
        ),
    },
    "4 Enhanced": {
        "new_settings": {"AdxRiseBars": 2, "CrossoverBars": 1},
        "bar_values": [22, 33, 44, 55],
        "grid": {
            "UseSessionFilter": [False, True], "SessionStartTime": "02:00:00", "SessionEndTime": "08:30:00",
            "UseStopLoss": [False, True], "StopLossTicks": [40, 160],
            "UseTakeProfit": [False, True], "TakeProfitTicks": [80, 320],
            "UseTrailingStop": [False, True], "UseMaxDailyTrades": True, "MaxDailyTrades": [1, 10],
            "AdxRiseBars": [1, 2, 3], "CrossoverBars": [1, 2, 3],
        },
        "es": {"StopLossTicks": [8, 32], "TakeProfitTicks": [16, 64],
               "TrailActivationTicks": 6, "TrailStepTicks": 2},
        "notes": (
            "The 33-minute reference uses the June bracket-free setup and replica defaults where the panel "
            "was unpublished. Compare unrestricted entries with the earlier grid's 02:00–08:30 Central window. "
            "The brackets span the earlier narrow, middle and wide distances. Compare a fixed stop with a "
            "trailing stop and one, three or five entries per day. ES brackets and trailing distances are "
            "one fifth of NQ. Both sides enter one contract and the currency and drawdown gates stay off. "
            "ADX rise is measured against one to three bars ago, centered on the original two. A one- to "
            "three-bar MACD crossover window includes the most recent bar alone. Four intervals spaced "
            "11 minutes apart test faster and slower decisions than the 33-minute reference. "
            "The grid first laid out kept the stop and the target on in every set, at three distances each "
            "(40, 160 and 280 ticks; 80, 320 and 560), and capped entries at one, three or five a day. It could "
            "not run the reference set-up's own family, which has neither stop nor target and no cap. On "
            "2026-11-29 at 09:57 Central, before any run of this grid had started, I gave each of the two a "
            "switch and two distances (off, 40 or 160 ticks; off, 80 or 320) and made the cap one or ten, ten "
            "being the reference value: the reference run has four or more entries on 41 of its 805 days "
            "with an entry, six or more on 4, and never more than seven (my count from its trade list, with "
            "entries stamped from 17:00 Central counted to the next day). Each size is run twice while its "
            "switch is off, so seven of every sixteen sets repeat another."
        ),
    },
    "4455": {
        "new_settings": {"AdxRiseBars": 2, "ExitCrossoverBars": 1},
        "bar_values": [22, 33, 44],
        "grid": {
            "UseSessionFilter": [False, True], "SessionStartTime": "17:00:00", "SessionEndTime": "22:00:00",
            "UseStopLoss": [False, True], "StopLossTicks": [40, 160],
            "UseTakeProfit": [False, True], "TakeProfitTicks": [80, 320],
            "UseTrailingStop": [False, True], "UseMACDExit": [False, True],
            "UseMaxDailyTrades": True, "MaxDailyTrades": [1, 10],
            "AdxRiseBars": [1, 2, 3], "ExitCrossoverBars": [1, 2, 3],
        },
        "es": {"StopLossTicks": [8, 32], "TakeProfitTicks": [16, 64],
               "TrailActivationTicks": 6, "TrailStepTicks": 2},
        "notes": (
            "The June 33-minute reference disables stop and target. The grid tests its earlier 17:00–22:00 "
            "Central window on/off, with both entry filters required and one contract on either side. "
            "Brackets span the earlier narrow, middle and wide distances. Trailing and MACD exits can each "
            "be switched on. ES bracket and trail distances are one fifth of NQ. "
            "The daily cap allows one, three or five entries, with currency and drawdown gates off. "
            "Compare rising ADX against one to three bars ago, centered on the two-bar reference. The "
            "opposite MACD exit tests one to three bars, from the original immediate cross through a "
            "longer lookback. The 22-, 33- and 44-minute charts compare shorter and longer decision bars. "
            "The grid first laid out kept the stop and the target on in every set, at three distances each "
            "(40, 160 and 280 ticks; 80, 320 and 560), and capped entries at one, three or five a day. It could "
            "not run the reference set-up's own family, which has neither stop nor target and no cap. On "
            "2026-11-29 at 09:57 Central, before any run of this grid had started, I gave each of the two a "
            "switch and two distances (off, 40 or 160 ticks; off, 80 or 320) and made the cap one or ten, ten "
            "being the reference value: the reference run has three or more entries on 13 of its 583 days "
            "with an entry, and never more than four (my count from its trade list, with entries stamped "
            "from 17:00 Central counted to the next day). Each size is run twice while its switch is off, and "
            "the exit's lookback three times while the MACD exit is off, so most sets repeat another."
        ),
    },
    "133": {
        "new_settings": {"IceBypassThresholdPct": 100.0},
        "bar_values": [18, 27, 42],
        "grid": {
            "TradingStartTime": [545, 1345, 2145], "TradingEndTime": [0, 800, 1600],
            "FlattenTime": [1200, 1500], "StopOffsetTicks": [8, 16, 24], "Target1Pct": [20, 40, 60],
            "UseMidBandExit": [False, True], "MaxDailyTrades": [0, 3, 6], "BollingerStdDev": [1.2, 1.5],
        },
        "es": {"LimitOffsetTicks": 1, "StopOffsetTicks": [2, 3, 4], "Target1Pct": [4, 8, 12], "TrailStopTicks": 3},
        "notes": (
            "The 27-minute book bar sits between 18 and 42 minutes. The July 21:45–00:00 reference is one of nine "
            "clock pairs covering morning, afternoon and overnight. Compare noon and 15:00 cutoffs, applied only "
            "when inside the window. Stops and targets span half to one-and-a-half times the NQ default. Target1Pct "
            "is a distance in ticks. ES uses roughly one fifth of NQ's entry and bracket distances, rounded to "
            "whole ticks using an arithmetic stop grid. Test the mid-band exit on/off and unlimited, three or six "
            "entries per session. MaxDailyLoss stays disabled. Bollinger deviation tests a narrower 1.2 versus the reference 1.5. "
            "IceBypassThresholdPct keeps the replica's 100% shortcut. Unsupported filters "
            "and runner trailing remain disabled, with ReentryBars fixed at two."
        ),
    },
    "101v2": {
        "new_settings": {
            "SessionStartHour": 9, "SessionStartMinute": 30, "SessionStartSecond": 0,
            "SessionEndHour": 15, "SessionEndMinute": 50, "SessionEndSecond": 0,
            "RsiSmooth": 1, "LongRsiLower": 40, "LongRsiUpper": 70,
            "ShortRsiLower": 30, "ShortRsiUpper": 60,
            "VolumeLookbackBars": 1, "MomentumLookbackBars": 1,
        },
        "bar_values": [60, 90, 120],
        "grid": {
            "SessionStartHour": [7, 9],
            "SessionEndHour": [13, 15],
            "RiskPerTradePoints": [10, 25],
            "RewardToRiskRatio": [1.0, 2.0, 3.0],
            "TrailingStopTrigger": [0.5, 1.0],
            "TrailingStopDistance": [0.75, 1.25],
            "LongRsiLower": [25, 40, 55],
            "ShortRsiUpper": [45, 60, 75],
        },
        "es": {"RiskPerTradePoints": 5},
        "notes": (
            "The author used the defaults and selected 90-minute bars (May 12 post, line 61). "
            "The strategy fixes DefaultQuantity at one and needs the open VWAPx indicator. "
            "The inclusive Central gate controls both new entries and trailing-stop updates. "
            "Test 07:30 or 09:30 through 13:50 or 15:50, and 60, 90 and 120 minutes for bar-close sensitivity. "
            "The new endpoint minutes and seconds retain the replica's precision. "
            "Compare 10 and 25 points of NQ risk against one, two or three units of reward. "
            "One fifth of those distances clips to the five-point minimum on ES. "
            "Try breakeven after half or all of the initial risk, with trails of 0.75 or 1.25 times risk. "
            "The daily loss limit stays at the reference $600 and the trailing drawdown at the reference $2,000. "
            "Neither acts in a back-test of this class, and neither do the losing-streak and consistency tests: the class "
            "updates the realized results they read only for an execution whose side NinjaTrader reports as Flat, and "
            "NinjaTrader reports Long or Short. Two probe runs on 2026-11-29 at 09:00 Central, with those limits tightened, "
            "returned the reference run's trade list byte for byte. The grid first laid out gave DailyLossLimit two values "
            "($400 and $600 on NQ, $250 and $500 on ES), which would have run every other combination twice; I took it "
            "out on 2026-11-29 at 09:10 Central, before any run of this grid had started. "
            "Test the long RSI floor and short RSI ceiling ±15 points around 40/60, keeping both RSI bands open. "
            "The other RSI bounds, RSI smoothing and the price and volume confirmation lags stay at replica "
            "defaults to leave room for session and exit combinations."
        ),
    },
    "3 Enhanced (February)": {
        "new_settings": {
            "SessionStartTime": 20000,
            "FirstShortStartTime": 40000,
            "BothDirectionsStartTime": 83000,
            "SecondLongStartTime": 120000,
            "SecondShortStartTime": 140000,
            "SessionEndTime": 160000,
        },
        "bar_values": [55, 88, 135],
        "grid": {
            "SessionStartTime": [10000, 20000],
            "FirstShortStartTime": [40000, 50000],
            "BothDirectionsStartTime": [73000, 83000],
            "SecondLongStartTime": [110000, 120000],
            "SecondShortStartTime": [130000, 140000],
            "SessionEndTime": [150000, 160000],
            "StopLossTicks": [40, 80, 120],
            "TakeProfitTicks": [80, 160],
            "MaxDailyTrades": [3, 20],
            "DailyLossLimit": [500, 1000],
        },
        "es": {
            "StopLossTicks": [8, 16, 24],
            "TakeProfitTicks": [16, 32],
            "DailyLossLimit": [250, 500],
        },
        "notes": (
            "Use the audited 88-minute NQ setup (Strategy3EnhancedIndep.md, lines 58–59). Set the platform "
            "strategy order quantity to one. The six new Central clock values mark the start, four direction "
            "transitions and the exclusive end. Each varies by an hour from the replica value. The ranges keep "
            "all six boundaries ordered in every combination. Keep both brackets on. Stop widths run from one "
            "to three times the original, target widths from one to two times. ES tick distances are one fifth "
            "of NQ's. Compare a three-entry limit with the reference 20. A $500 or $1,000 NQ daily loss cap "
            "and a $250 or $500 ES cap represent meaningful one-contract realized losses. For equivalent tick "
            "limits on MNQ or MES divide the mini dollar cap by ten. Keep all four unimplemented regime switches "
            "off and the live win-streak pause at its replica default. Use 55, 88 and 135 minutes to cover "
            "the bar-scale range within budget. The replica follows the archived basket comparison where the "
            "ES single-market result differs (Strategy3EnhancedIndep.md, lines 130–137)."
        ),
    },
    "3 Enhanced (July)": {
        "new_settings": {},
        "bar_values": [20, 26, 32, 42, 53],
        "grid": {
            "StartTime": [10000, 50000, 90000, 130000, 170000, 210000],
            "EndTime": [13000, 63000, 113000, 163000, 213000],
            "UseStopLoss": [False, True],
            "UseTakeProfit": [False, True],
            "StopLossTicks": [40, 120, 200],
            "TakeProfitTicks": [80, 240, 400],
        },
        "es": {"StopLossTicks": [8, 24, 40], "TakeProfitTicks": [16, 48, 80]},
        "notes": (
            "Use the July reference of 01:00–01:30 Central on 32-minute bars with both brackets off. Four-hour "
            "start and five-hour end steps test daytime and overnight gates. FlattenAtWindowEnd is inert in "
            "this replica, so its reference value stays on. With both bracket switches varied, the grid includes "
            "unbracketed, single-bracket and two-bracket entries. Amounts of one, three and five times the "
            "replica tick defaults cover the earlier stage's span. ES distances are one fifth of NQ's. The "
            "published PFE lengths, both directions and one contract are retained. There are no additional "
            "strategy literals to expose. Five bar periods span 20 to 53 minutes. The archived comparison "
            "covers the unbracketed panel (Strategy3EnhJulyIndep.md, lines 27–29)."
        ),
    },
    "131": {
        "new_settings": {
            "ForceChangeBars": 1, "SlopeComparisonBarsAgo": 2,
            "ForceLevelThreshold": 0.0, "ForceSlopeThreshold": 0.0,
            "MacdLevelThreshold": 0.0, "MacdSlopeThreshold": 0.0,
            "ImpulseThresholdPoints": 0.0, "OppositeDeltaThresholdPoints": 0.0,
            "ForceReversalThreshold": 0.0, "MacdReversalThreshold": 0.0,
        },
        "bar_values": [5, 8],
        "grid": {
            "StartTime": [83000, 213000], "EndTime": [13000, 83000, 153000],
            "FlattenAtWindowEnd": [False, True], "InitialStopTicks": [100, 200, 300],
            "TrailTriggerTicks": [100, 200], "TrailDistanceTicks": [100, 200],
            "ForceChangeBars": [1, 2], "SlopeComparisonBarsAgo": [2, 3],
        },
        "es": {"InitialStopTicks": [20, 40, 60], "TrailTriggerTicks": [20, 40], "TrailDistanceTicks": [20, 40]},
        "notes": (
            "The author used 5-minute Volumetric bars. The replica audit matched the reference trades on "
            "5-minute OHLCV (Strategy131Indep.md, line 3). Eight minutes tests slower aggregation. The 08:30 and 21:30 "
            "starts cross an afternoon, morning or 01:30 overnight end. Equal endpoints admit the whole session. "
            "Test both window flatten choices with the reference opposite-delta filter on. Stops span half to "
            "one-and-a-half times the reference and the trail tests half or full activation and distance. ES tick "
            "distances are one fifth of NQ's. ForceChangeBars tests one or two closes back for raw Force. "
            "SlopeComparisonBarsAgo tests two or three bars back against the last completed signal bar for Force, "
            "MACD and price changes. Force/MACD level and slope, impulse, opposite-delta and reversal magnitude "
            "thresholds retain the replica's zero crossings. A multiplicative range around zero has no width. "
            "There is no daily dollar cap or position-size feedback."
        ),
    },
}

for _id, _stops, _targets in (
    ("210A", [0.5, 1, 1.5], [2, 4, 6]),
    ("210B", [0.75, 1.5, 2.25], [3, 6, 9]),
):
    _PLANS[_id] = {
        "new_settings": {
            "AtrPeriod": 14,
            "MinimumStopPoints": 1.0,
            "MinimumStopTicks": 1,
            "MinimumTargetTicks": 1,
        },
        "bar_values": [1],
        "grid": {
            "StartTime": [20000, 93500],
            "EndTime": [155500, 220000],
            "StopAtrMult": _stops,
            "TargetAtrMult": _targets,
            "MaxTradesPerDay": [2, 4, 6],
            "DailyLossLimit": 50000000,
            "AtrPeriod": [8, 14, 20],
        },
        "es": {"MinimumStopPoints": 0.2},
        "notes": (
            "Use the one-minute reference series. Pair 02:00 and 09:35 CT starts with 15:55 and 22:00 ends "
            "to include the reference session and measure the effect of extending it in either direction. "
            "Test half, original and one-and-a-half times each reference ATR bracket and two, four or six "
            "qualifying attempts per day. The $50M limit neutralizes the dollar gate. Vary ATR over 8/14/20 "
            "bars because it normalizes the entry test and sets both bracket distances. Keep the NQ point "
            "floor at 1.0 and scale it to 0.2 on ES, approximately one fifth. Both instruments retain the "
            "one-tick minimum on each rounded bracket. Entries submit one contract."
            + (" The single-contract pyramid cap disables adds. Signal reversal stays off and CalendarCells is empty."
               if _id == "210B" else "")
        ),
    }

_OPENING = {
    "new_settings": {"EntrySecond": 0},
    "bar_values": [40, 60, 80, 100],
    "grid": {
        "EntryHour": [7, 8, 9],
        "StopAtrMult": [2.0, 3.0, 4.0, 5.0, 6.0],
        "TargetAtrMult": [0.75, 1.5, 2.25],
        "AtrPeriod": [8, 14, 20],
    },
    # the two fallback distances act only before ATR has its first value (the first AtrPeriod bars of a run), so they
    # are held: at the reference set-up's values on NQ and at one fifth of them on ES (the middle values of the lists
    # first laid out: 320/640/960 and 120/240/360 ticks on NQ, 64/128/192 and 24/48/72 on ES)
    "es": {
        "FallbackStopTicks": 128,
        "FallbackTargetTicks": 48,
    },
}

_OPENING_NOTES = (
    "Test 07:30, 08:30 and 09:30 CT around the 08:30 cash-open reference. "
    "The new EntrySecond stays at zero on minute bars. "
    "Compare 40 to 100 minutes in 20-minute steps and ATR periods of 8, 14 and 20 bars. "
    "Stops span two to six ATR and targets span half to one and a half times the reference 1.5 ATR. "
    "The two fallback tick distances stay at their reference values on NQ and at one fifth of them on ES: the class uses "
    "them only for an entry made before ATR has its first value, which is the first AtrPeriod bars of a run. The grid "
    "first laid out gave each of them three values (half, all and one and a half times the reference), which would have "
    "run every other combination nine times; I took them out on 2026-11-29 at 08:46 Central, before any run of this grid "
    "had started. There is no dollar gate."
)

_PLANS["120a Enhanced (July)"] = {
    **_OPENING,
    "notes": (
        "The July roster lists 60-minute bars and an all-session schedule. The Enhanced panel supplies "
        "the entry clock and brackets (Strategy120aEnhIndep.md, lines 41–48). "
        "The same-date clock crossing and long-only rule stay in effect. Short and regime switches stay "
        "off, MaxBarsInTrade is inactive, and the strategy sets DefaultQuantity to one. "
        + _OPENING_NOTES
    ),
}
_PLANS["120a (June)"] = {
    **_OPENING,
    "notes": (
        "The June post specifies the 09:30 ET cash open on 60-minute bars (June 21 post, lines 177–185). "
        "The independent panel supplies the brackets (Strategy120aIndep.md, lines 33–37). "
        "Use Analyzer strategy order quantity one. This variant enters at the first eligible close at or "
        "after its clock threshold on an unused calendar date, including eligible evening closes. "
        + _OPENING_NOTES
    ),
}


def _build_entries():
    worklist = json.loads(Path(__file__).with_name("ats_worklist.json").read_text(encoding="utf-8"))
    rows = {r["strategy"]: r for r in worklist}
    result = []
    for reference in sorted(ATS + PARSER_BLOCKED, key=lambda r: r["rank"]):
        ident = reference["id"]
        plan = _PLANS[ident]
        cls = reference["cls"].removesuffix("Indep") + "Optimized"
        # The earlier baselines include the panel defaults for every unpublished
        # setting. validate_opt compares coverage against the current replica.
        parity = dict(reference["baseline"])
        nq = {**parity, **plan["grid"]}
        es = {**nq, **plan["es"]}
        result.append({
            "id": ident,
            "rank": reference["rank"],
            "replica_cls": reference["cls"],
            "replica_source": reference["source"],
            "cls": cls,
            "source": f"cs/{cls}.cs",
            "extra_files": list(rows[ident]["extra_files"]),
            "new_settings": dict(plan["new_settings"]),
            "bar_value": reference["bar_value"],
            "bar_values": list(plan["bar_values"]),
            "parity": parity,
            "stage1": {"NQ": deepcopy(nq), "ES": deepcopy(es)},
            "alpha": reference["alpha"],
            "notes": plan["notes"] + " Reference setup: " + reference["baseline_source"] + ".",
        })
    return result


ATS_OPT = _build_entries()
# Enhanced 1 joined on 2026-11-30 (its gates were identified that night); its entry was written separately (opt/e1/opt), same format
for _name in ("extra_1Enh.json", "extra_112.json", "extra_120b.json", "extra_120c.json"):          # 112 joined the same day (round 9 to 11); 120b and 120c on 2026-12-01
    _extra = Path(__file__).with_name(_name)
    if _extra.exists():
        ATS_OPT.append(json.loads(_extra.read_text(encoding="utf-8")))


def stage1_grid(entry, instrument):
    """Return the complete stage-one inputs for a mini or its micro counterpart."""
    mini = {"NQ": "NQ", "ES": "ES", "MNQ": "NQ", "MES": "ES"}[instrument]
    grid = deepcopy(entry["stage1"][mini])
    if instrument == mini:
        return grid
    if entry.get("micro_scale"):     # the author's classes: settings in account currency, one tenth on a micro
        for name in entry["micro_scale"]:
            v = grid.get(name)
            if isinstance(v, (list, tuple)):
                grid[name] = [x / 10 for x in v]
            elif v is not None:
                grid[name] = v / 10
        return grid
    # Only these strategies run with active dollar caps. The micro contract's
    # point value is one tenth of the mini's. 101v2 enforces both dollar minima.
    if entry["id"] == "3 Enhanced (February)":
        grid["DailyLossLimit"] = [dollars / 10 for dollars in grid["DailyLossLimit"]]
    elif entry["id"] == "101v2":
        daily = grid["DailyLossLimit"]
        grid["DailyLossLimit"] = (sorted({max(200.0, dollars / 10) for dollars in daily})
                                  if isinstance(daily, (list, tuple)) else max(200.0, daily / 10))
        grid["TrailingDrawdownLimit"] = max(500.0, grid["TrailingDrawdownLimit"] / 10)
    return grid
