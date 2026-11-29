"""Stage-one Strategy Analyzer grids. All clocks are US Central.

The reference baseline and the optimizer overrides are separate so the reference
can also be run by itself. Each window is evaluated on the strategy's bar clock.
Numeric window endpoints are independent axes. ES overrides apply after stage1.
MNQ reuses NQ settings and MES reuses ES settings, with one contract per entry.
Tick and point distances transfer directly within a mini/micro pair. For an
active dollar limit, one tenth of the mini value gives the same distance in
ticks on the micro, subject to the property's minimum. Use Analyzer strategy
order quantity one for entries that obtain their size from the platform.
"""

ATS = [
    {
        "id": "115",
        "rank": 1,
        "cls": "Strategy115Indep",
        "source": "/mnt/data/ats-strategies-backtests/2026-11-24-replication/round2/R2_NG/Strategy115Indep.cs",
        "bar_value": 73,
        "roots": ["NQ", "ES"],
        "baseline": {
            "EnableTimeFilter": True,
            "StartTime": 123000,
            "EndTime": 160000,
            "FlattenAtWindowEnd": True,
            "Quantity": 1,
            "Direction": "Both",
            "Maxpnl": 50000000,
            "Minpnl": -50000000,
        },
        "baseline_source": "/mnt/data/ats-strategies/downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:11",
        "clock_note": (
            "July 2026 forward-test table explicitly labels all hours US Central "
            "(/mnt/data/ats-strategies/downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:2). "
            "12:30–16:00 stays on the Chicago clock."
        ),
        "fixed": {
            "EnableTimeFilter": True,
            "Quantity": 1,
            "Direction": "Both",
            "Maxpnl": 50000000,
            "Minpnl": -50000000,
        },
        "stage1": {
            "StartTime": [13000, 23000, 33000, 43000, 63000, 83000, 103000, 123000, 143000, 163000, 183000, 203000, 223000],
            "EndTime": [0, 20000, 40000, 60000, 80000, 100000, 120000, 140000, 160000, 200000, 210000, 220000],
            "FlattenAtWindowEnd": [False, True],
        },
        "stage1_ES": {},
        "alpha": (
            "A rise in PFE(Close, 14, 10) selects a long entry or reversal. A flat or falling PFE "
            "selects a short entry or reversal."
        ),
        "notes": (
            "The 73-minute bar and window come from the unlettered deployment. The panel supplies "
            "the remaining reference values "
            "(/mnt/data/ats-strategies/independent-strategies/Strategy115Indep.md:34 and :36). "
            "Quantity fixes each entry at one and Both preserves reversal behavior. The ±$50M "
            "lifetime realized caps are effectively neutral. There are no bracket parameters. The "
            "enum is scalar in mkqueue, so an active time filter, 12–13 distinct clock endpoints "
            "per axis and flattening supply the trials. On regular 73-minute bars, 02:30–08:00, "
            "08:30–16:00 and 16:30–22:00 admit the same eligible decision closes as the European, "
            "cash and evening windows respectively. The historical terminal bar cannot initiate a "
            "trade. Cross-midnight combinations are supported."
        ),
    },
    {
        "id": "134",
        "rank": 2,
        "cls": "Strategy134Indep",
        "source": "/mnt/data/ats-strategies-backtests/2026-11-24-replication/Strategy134/Strategy134Indep.cs",
        "bar_value": 34,
        "roots": ["NQ", "ES"],
        "baseline": {
            "EnableTimeFilter": True,
            "StartTime": 173000,
            "EndTime": 224500,
            "FlattenAtWindowEnd": True,
            "Quantity": 1,
            "Direction": "Both",
            "SwingStrength": 5,
        },
        "baseline_source": "/mnt/data/ats-strategies/downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:40",
        "clock_note": (
            "July 2026 forward-test table explicitly labels all hours US Central "
            "(/mnt/data/ats-strategies/downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:2). "
            "17:30–22:45 stays on the Chicago clock."
        ),
        "fixed": {
            "EnableTimeFilter": True,
            "Quantity": 1,
            "Direction": "Both",
            "SwingStrength": 5,
        },
        "stage1": {
            "StartTime": [14500, 24500, 34500, 44500, 54500, 64500, 74500, 84500, 113000, 133000, 153000, 173000],
            "EndTime": [83000, 103000, 123000, 144500, 154500, 164500, 174500, 184500, 194500, 204500, 214500, 224500, 234500],
            "FlattenAtWindowEnd": [False, True],
        },
        "stage1_ES": {},
        "alpha": (
            "While flat, buy when the previous close was at or below confirmed Swing(5) support "
            "and the current close reclaims it. Sell short on the corresponding close back below "
            "resistance."
        ),
        "notes": (
            "The reference is the unlettered deployment. Panel settings are documented in "
            "/mnt/data/ats-strategies-backtests/2026-11-24-replication/Strategy134/Strategy134Indep.cs:5. "
            "Quantity fixes each entry at one. Both sides and Swing strength 5 preserve the "
            "reclaim/rejection rule. There are no dollar limits or fixed-distance brackets. The "
            "enum is scalar in mkqueue, so an active time filter, 12–13 distinct clock endpoints "
            "per axis and flattening supply the trials. On a regular 34-minute series, "
            "01:45–08:30, 08:45–14:45 and 17:30–21:45 admit the same decision closes as the "
            "European, cash and evening windows respectively. Cross-midnight combinations are "
            "supported."
        ),
    },
    {
        "id": "159",
        "rank": 4,
        "cls": "Strategy159Indep",
        "source": "/mnt/data/ats-strategies-backtests/2026-11-24-replication/round2/R2_159/Strategy159Indep.cs",
        "bar_value": 5,
        "roots": ["NQ", "ES"],
        "baseline": {
            "PredictiveFactor": 13,
            "ShowOutputPanel": True,
            "EnableTimeFilter": True,
            "StartTime": 20000,
            "EndTime": 50000,
            "FlattenAtWindowEnd": True,
            "RSIPeriod": 14,
            "OverboughtLevel": 80,
            "OversoldLevel": 20,
            "BBPeriod": 73,
            "BBStdDev": 20,
            "ATRStopMultiplierRange": 5,
            "PositionSizingAdjustmentFactor": 0.5,
            "BasePositionSize": 1,
            "MaxPositionSize": 1,
            "BreakoutLookbackBars": 9,
            "ATRStopMultiplierTrend": 5,
            "LookbackPeriodForPerformance": 36,
            "FastEMAPeriod": 20,
            "SlowEMAPeriod": 50,
            "ATRPeriod": 14,
            "RegimeSlopeThreshold": 0.2,
            "VolatilityThreshold": 18,
        },
        "baseline_source": "/mnt/data/ats-strategies/independent-strategies/Strategy159Indep.md:43",
        "clock_note": (
            "The audit gives 02:00–05:00 on a Central platform "
            "(/mnt/data/ats-strategies/independent-strategies/Strategy159Indep.md:13). No time "
            "shift."
        ),
        "fixed": {
            "PredictiveFactor": 13,
            "ShowOutputPanel": False,
            "EnableTimeFilter": True,
            "RSIPeriod": 14,
            "OverboughtLevel": 80,
            "OversoldLevel": 20,
            "BBPeriod": 73,
            "BBStdDev": 20,
            "PositionSizingAdjustmentFactor": 0.5,
            "BasePositionSize": 1,
            "MaxPositionSize": 1,
            "BreakoutLookbackBars": 9,
            "LookbackPeriodForPerformance": 36,
            "FastEMAPeriod": 20,
            "SlowEMAPeriod": 50,
            "ATRPeriod": 14,
            "RegimeSlopeThreshold": 0.2,
        },
        "stage1": {
            "StartTime": [20000, 83000, 170000],
            "EndTime": [50000, 82900, 150000, 220000],
            "FlattenAtWindowEnd": [False, True],
            "ATRStopMultiplierRange": [2, 3.5, 5, 6.5],
            "ATRStopMultiplierTrend": [2, 3.5, 5, 6.5],
            "VolatilityThreshold": [18],
        },
        "stage1_ES": {
            "VolatilityThreshold": [3.6],
        },
        "alpha": (
            "In the Mixed regime, a trend buy requires close > EMA20 > EMA50 and positive MACD "
            "above its signal, with mirror comparisons for a short. The range playbook buys "
            "RSI(14) below 20 (below 30 when price is under the Bollinger middle), or sells "
            "above 80 (above 70 when price is over the middle)."
        ),
        "notes": (
            "The author does not give a live bar interval "
            "(/mnt/data/ats-strategies/content/strategy-descriptions/2026-09-16-automated-trading-strategy-159-the/index.md:135). "
            "The 5-minute audit records the 23 panel settings "
            "(/mnt/data/ats-strategies/independent-strategies/Strategy159Indep.md:27–32). The "
            "panel cap of three is reduced to one. Base, cap and built-in floor are one, so regime "
            "and volatility adjustments cannot change trade size. Rolling results can still select "
            "which playbook receives the single contract. The 18-point sizing threshold is 3.6 "
            "points on ES and is inactive at this cap. Keep classifier settings and performance "
            "history fixed and disable panel logging for the optimizer. No realized-dollar limit. "
            "08:29 admits the same European close bars as an exclusive 08:30 end on a 5-minute "
            "chart, while allowing the cash opener as a separate start."
        ),
    },
    {
        "id": "210A",
        "rank": 6,
        "cls": "Strategy210AIndep",
        "source": "/mnt/data/ats-strategies-backtests/2026-11-24-replication/round2/R2_210/Strategy210AIndep.cs",
        "bar_value": 1,
        "roots": ["NQ", "ES"],
        "baseline": {
            "Window": 8,
            "LaminarRe": 99,
            "TurbulentRe": 199,
            "MinFlowAtr": 0.55,
            "MaxFlowAtr": 1.5,
            "StopAtrMult": 1,
            "TargetAtrMult": 4,
            "DailyLossLimit": 1000,
            "MaxTradesPerDay": 6,
            "StartTime": 93500,
            "EndTime": 155500,
        },
        "baseline_source": "/mnt/data/ats-strategies/content/strategy-descriptions/2026-10-08-automated-trading-strategy-210-the/index.md:168",
        "clock_note": (
            "The 2026 replica audit uses the Central platform clock "
            "(/mnt/data/ats-strategies/independent-strategies/Strategy210Indep.md:13). The "
            "inclusive 09:35–15:55 gate is documented at line 20. No time shift."
        ),
        "fixed": {
            "Window": 8,
            "LaminarRe": 99,
            "TurbulentRe": 199,
            "MinFlowAtr": 0.55,
            "MaxFlowAtr": 1.5,
            "DailyLossLimit": 50000000,
        },
        "stage1": {
            "StartTime": [20000, 83000, 93500],
            "EndTime": [150000, 155500, 220000],
            "StopAtrMult": [0.5, 1, 1.5],
            "TargetAtrMult": [2, 4, 6],
            "MaxTradesPerDay": [2, 4, 6, 8],
        },
        "stage1_ES": {},
        "alpha": (
            "Follow the sign of the eight-bar net close change when mean absolute one-bar change "
            "divided by ATR(14) is between 0.55 and 1.5 inclusive. A zero net change skips entry."
        ),
        "notes": (
            "The author specifies NQ one minute and publishes the bracket comparison "
            "(/mnt/data/ats-strategies/content/strategy-descriptions/2026-10-08-automated-trading-strategy-210-the/index.md:126). "
            "Remaining panel settings are documented in "
            "/mnt/data/ats-strategies/independent-strategies/Strategy210Indep.md:29–36. Market "
            "entries are hard-coded to one. Keep the eight-bar flow test, activity band and "
            "Reynolds panel values fixed. The $50M cap neutralizes the daily realized-loss gate on "
            "minis and micros. Submissions per date remain bounded. ATR multiples adapt to each "
            "instrument. The one-point stop floor is hard-coded. The entry gate requires start ≤ "
            "end. An 02:00 start adds the European morning and a 22:00 end adds the evening to a "
            "daytime window. All combinations admit entries."
        ),
    },
    {
        "id": "5 Enhanced",
        "rank": 7,
        "cls": "Strategy5EnhancedIndep",
        "source": "/mnt/data/ats-strategies-backtests/2026-11-24-replication/Strategy5Enhanced/Strategy5EnhancedIndep.cs",
        "bar_value": 33,
        "roots": ["NQ", "ES"],
        "baseline": {
            "MACDFast": 12,
            "MACDSlow": 26,
            "MACDSmooth": 9,
            "RSSPeriod": 10,
            "RSSSmooth": 40,
            "RSSSignal": 5,
            "DSPeriod": 10,
            "DSUpperThreshold": 90,
            "DSLowerThreshold": 10,
            "CrossoverBars": 2,
            "AllowLongs": True,
            "AllowShorts": True,
            "UseSessionFilter": True,
            "SessionStartTime": 73000,
            "SessionEndTime": 140000,
            "UseWeekFilter": False,
            "TradeWeek1": True,
            "TradeWeek2": True,
            "TradeWeek3": True,
            "TradeWeek4": True,
            "TradeWeek5": True,
            "UseStopLoss": False,
            "StopLossTicks": 40,
            "UseTakeProfit": False,
            "TakeProfitTicks": 80,
            "UseTrailingStop": False,
            "TrailActivationTicks": 30,
            "TrailStepTicks": 10,
            "UseMACDExit": True,
            "UseDailyProfitTarget": False,
            "DailyProfitTarget": 2000.0,
            "UseDailyStopLoss": False,
            "DailyStopLoss": 1000.0,
            "UseMaxDailyTrades": False,
            "MaxDailyTrades": 10,
            "UseDrawdownLimit": False,
            "MaxDrawdownPercent": 5.0,
        },
        "baseline_source": "/mnt/data/ats-strategies/content/strategy-descriptions/2026-06-11-automated-trading-strategies-4-enhanced/index.md:86",
        "clock_note": (
            "The June 2026 example explicitly specifies 08:30–15:00 Eastern, or 07:30–14:00 "
            "Central "
            "(/mnt/data/ats-strategies/content/strategy-descriptions/2026-06-11-automated-trading-strategies-4-enhanced/index.md:86). "
            "Its stated zone applies to this example. The independent panel's default 08:30–15:00 "
            "is platform Central "
            "(/mnt/data/ats-strategies/independent-strategies/Strategy5EnhancedIndep.md:45)."
        ),
        "fixed": {
            "UseDailyStopLoss": False,
            "UseDailyProfitTarget": False,
            "UseDrawdownLimit": False,
            "UseTrailingStop": False,
            "MACDFast": 12,
            "MACDSlow": 26,
            "MACDSmooth": 9,
            "RSSPeriod": 10,
            "RSSSmooth": 40,
            "RSSSignal": 5,
            "DSPeriod": 10,
            "DSUpperThreshold": 90,
            "DSLowerThreshold": 10,
            "CrossoverBars": 2,
            "AllowLongs": True,
            "UseSessionFilter": True,
            "MaxDailyTrades": 1,
        },
        "stage1": {
            "SessionStartTime": [20000, 73000, 83000, 170000],
            "SessionEndTime": [82959, 140000, 150000, 220000],
            "UseStopLoss": [False, True],
            "UseTakeProfit": [False, True],
            "UseMACDExit": [False, True],
            "AllowShorts": [False, True],
            "UseMaxDailyTrades": [False, True],
            "StopLossTicks": [40],
            "TakeProfitTicks": [80],
        },
        "stage1_ES": {
            "StopLossTicks": [8],
            "TakeProfitTicks": [16],
        },
        "alpha": (
            "An upward MACD(12,26,9) cross within two bars requires a double stochastic(10) on "
            "RSS(10,40,5) of at least 90. A downward cross requires a reading of at most 10."
        ),
        "notes": (
            "Use the 33-minute series from "
            "/mnt/data/ats-strategies/data/ocr/eaffc429ac965fd973865f9ff8d60755bdc79e524c4652489ee7ebc0a77bf37a.txt:4,7 "
            "with the June session example and both brackets off "
            "(/mnt/data/ats-strategies/content/strategy-descriptions/2026-06-11-automated-trading-strategies-4-enhanced/index.md:252). "
            "The specific forward slot's full panel is unpublished. Other settings use replica "
            "defaults. Keep all signal settings and longs fixed. DefaultQuantity is one "
            "(/mnt/data/ats-strategies-backtests/2026-11-24-replication/Strategy5Enhanced/Strategy5EnhancedIndep.cs:69) "
            "with no results-based sizing. Disable currency gates, drawdown and trailing. Test a "
            "one-entry daily cap on/off. Enabled stop/target use 40/80 NQ or 8/16 ES ticks. The "
            "class excludes the end and wraps across midnight "
            "(/mnt/data/ats-strategies-backtests/2026-11-24-replication/Strategy5Enhanced/Strategy5EnhancedIndep.cs:209). "
            "On whole-minute bars 08:29:59 gives the same European cutoff as 08:30:00, and "
            "08:30–08:29:59 covers the whole session. The Cartesian grid also includes US cash, "
            "the evening and the author's Eastern example in CT."
        ),
    },
    {
        "id": "210B",
        "rank": 8,
        "cls": "Strategy210BIndep",
        "source": "/mnt/data/ats-strategies-backtests/2026-11-24-replication/round2/R2_210/Strategy210BIndep.cs",
        "bar_value": 1,
        "roots": ["NQ", "ES"],
        "baseline": {
            "Window": 8,
            "LaminarRe": 99,
            "TurbulentRe": 198,
            "MinFlowAtr": 0.55,
            "MaxFlowAtr": 1.5,
            "StopAtrMult": 1.5,
            "TargetAtrMult": 6,
            "DailyLossLimit": 1000,
            "MaxTradesPerDay": 6,
            "StartTime": 93500,
            "EndTime": 155500,
            "MaxPyramidContracts": 1,
            "ReverseSignals": False,
            "CalendarCells": "",
        },
        "baseline_source": "/mnt/data/ats-strategies/content/strategy-descriptions/2026-10-08-automated-trading-strategy-210-the/index.md:168",
        "clock_note": (
            "The 2026 replica audit uses the Central platform clock "
            "(/mnt/data/ats-strategies/independent-strategies/Strategy210Indep.md:13). The "
            "inclusive 09:35–15:55 gate is documented at line 20. No time shift."
        ),
        "fixed": {
            "Window": 8,
            "LaminarRe": 99,
            "TurbulentRe": 198,
            "MinFlowAtr": 0.55,
            "MaxFlowAtr": 1.5,
            "DailyLossLimit": 50000000,
            "MaxPyramidContracts": 1,
            "ReverseSignals": False,
            "CalendarCells": "",
        },
        "stage1": {
            "StartTime": [20000, 83000, 93500],
            "EndTime": [150000, 155500, 220000],
            "StopAtrMult": [0.75, 1.5, 2.25],
            "TargetAtrMult": [3, 6, 9],
            "MaxTradesPerDay": [2, 4, 6, 8],
        },
        "stage1_ES": {},
        "alpha": (
            "Follow the sign of the eight-bar net close change when mean absolute one-bar change "
            "divided by ATR(14) is between 0.55 and 1.5 inclusive. A zero net change skips entry."
        ),
        "notes": (
            "The author specifies NQ one minute and publishes the bracket comparison "
            "(/mnt/data/ats-strategies/content/strategy-descriptions/2026-10-08-automated-trading-strategy-210-the/index.md:126). "
            "Remaining panel settings are documented in "
            "/mnt/data/ats-strategies/independent-strategies/Strategy210Indep.md:29–36. Each entry "
            "is one and the position cap of one disables additions. Keep signal reversal off and "
            "the calendar filter empty. Keep the eight-bar flow test, activity band and Reynolds "
            "panel values fixed. The $50M cap neutralizes the daily realized-loss gate on minis "
            "and micros. Submissions per date remain bounded. ATR multiples adapt to each "
            "instrument. The one-point stop floor is hard-coded. The entry gate requires start ≤ "
            "end. An 02:00 start adds the European morning and a 22:00 end adds the evening to a "
            "daytime window. All combinations admit entries."
        ),
    },
    {
        "id": "130",
        "rank": 9,
        "cls": "Strategy130Indep",
        "source": "/mnt/data/ats-strategies-backtests/2026-11-24-replication/Strategy130/Strategy130Indep.cs",
        "bar_value": 5,
        "roots": ["NQ", "ES"],
        "baseline": {
            "Direction": "Both",
            "Quantity": 1,
            "MACDFast": 12,
            "MACDSlow": 26,
            "MACDSmooth": 9,
            "MACDThreshold": 2.0,
            "TrendFilterPeriod": 200,
            "SessionStartHour": 12,
            "SessionStartMinute": 0,
            "SessionEndHour": 13,
            "SessionEndMinute": 30,
            "StopLossTicks": 50,
            "TrailActivationTicks": 100,
            "TrailDistanceTicks": 60,
            "DailyLossFloorTicks": 50,
            "DailyProfitCeilingTicks": 100,
        },
        "baseline_source": "/mnt/data/ats-strategies/downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:32",
        "clock_note": (
            "The July 2026 portfolio marks all windows as US Central "
            "(/mnt/data/ats-strategies/downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:2). "
            "Its 12:00–13:30 CT window requires no conversion."
        ),
        "fixed": {
            "Quantity": 1,
            "Direction": "Both",
            "MACDFast": 12,
            "MACDSlow": 26,
            "MACDSmooth": 9,
            "MACDThreshold": 2.0,
            "TrendFilterPeriod": 200,
        },
        "stage1": {
            "SessionStartHour": [2, 7, 12],
            "SessionEndHour": [13, 16, 19, 22],
            "StopLossTicks": [25, 50, 75],
            "TrailActivationTicks": [50, 100, 150],
            "TrailDistanceTicks": [30, 60, 90],
            "DailyLossFloorTicks": [50, 100, 150],
            "DailyProfitCeilingTicks": [100],
        },
        "stage1_ES": {
            "StopLossTicks": [5, 10, 15],
            "TrailActivationTicks": [10, 20, 30],
            "TrailDistanceTicks": [6, 12, 18],
            "DailyLossFloorTicks": [10, 20, 30],
            "DailyProfitCeilingTicks": [20],
        },
        "alpha": (
            "Long requires an upward MACD(12,26,9) signal-line cross above +2 points and a close "
            "above SMA(200). Short requires a downward cross below −2 and a close below SMA(200)."
        ),
        "notes": (
            "The author deployed NQ 1,000-tick bars. The five-minute run with the same defaults is "
            "documented at "
            "/mnt/data/ats-strategies/independent-strategies/Strategy130Indep.md:72-74,110. "
            "Quantity stays at one, both directions stay enabled, and the MACD and SMA inputs "
            "retain the published test. Start minutes stay at :00 and end minutes at :30. Starts "
            "through noon and ends from 13:30 onward keep every combination tradable under the "
            "same-day gate. The extended windows add Europe, US cash and evening observations "
            "around the reference. Daily accounting uses realized ticks times quantity. At one NQ "
            "contract the stop ranges from $125 to $375, activation $250–750, trail $150–450, "
            "gross-loss floor $250–750 and net-profit ceiling $500. At one ES contract those "
            "values are $62.50–187.50, $125–375, $75–225, $125–375 and $250 respectively. Micro "
            "tick settings carry over directly."
        ),
    },
    {
        "id": "4 Enhanced",
        "rank": 10,
        "cls": "Strategy4EnhancedIndep",
        "source": "/mnt/data/ats-strategies-backtests/2026-11-24-replication/Strategy4Enhanced/Strategy4EnhancedIndep.cs",
        "bar_value": 33,
        "roots": ["NQ", "ES"],
        "baseline": {
            "MACDFast": 12,
            "MACDSlow": 26,
            "MACDSmooth": 9,
            "ADXPeriod": 14,
            "ADXThreshold": 25.0,
            "AllowLongs": True,
            "AllowShorts": True,
            "UseSessionFilter": False,
            "SessionStartTime": "08:30:00",
            "SessionEndTime": "15:00:00",
            "UseWeekFilter": False,
            "TradeWeek1": True,
            "TradeWeek2": True,
            "TradeWeek3": True,
            "TradeWeek4": True,
            "TradeWeek5": True,
            "UseStopLoss": False,
            "StopLossTicks": 40,
            "UseTakeProfit": False,
            "TakeProfitTicks": 80,
            "UseTrailingStop": False,
            "TrailActivationTicks": 30,
            "TrailStepTicks": 10,
            "UseDailyProfitTarget": False,
            "DailyProfitTarget": 2000.0,
            "UseDailyStopLoss": False,
            "DailyStopLoss": 1000.0,
            "UseMaxDailyTrades": False,
            "MaxDailyTrades": 10,
            "UseDrawdownLimit": False,
            "MaxDrawdownPercent": 5.0,
        },
        "baseline_source": "/mnt/data/ats-strategies/content/strategy-descriptions/2026-06-11-automated-trading-strategies-4-enhanced/index.md:252",
        "clock_note": (
            "The June 33-minute design specifies no clock "
            "(/mnt/data/ats-strategies/data/ocr/eaffc429ac965fd973865f9ff8d60755bdc79e524c4652489ee7ebc0a77bf37a.txt:4,6). "
            "The replica identifies the panel clocks as 08:30–15:00 platform time and the platform "
            "as US Central "
            "(/mnt/data/ats-strategies/independent-strategies/Strategy4EnhancedIndep.md:39,47). "
            "The session gate is off in the reference. The stage-one European window is "
            "02:00–08:30 CT."
        ),
        "fixed": {
            "MACDFast": 12,
            "MACDSlow": 26,
            "MACDSmooth": 9,
            "ADXPeriod": 14,
            "ADXThreshold": 25.0,
            "UseDailyStopLoss": False,
            "UseDailyProfitTarget": False,
            "UseDrawdownLimit": False,
            "UseTrailingStop": False,
            "AllowLongs": True,
            "UseStopLoss": True,
            "UseTakeProfit": True,
            "UseMaxDailyTrades": True,
            "SessionStartTime": "02:00:00",
            "SessionEndTime": "08:30:00",
        },
        "stage1": {
            "AllowShorts": [False, True],
            "UseSessionFilter": [False, True],
            "MaxDailyTrades": [1, 3, 5],
            "StopLossTicks": [40, 100, 160, 220, 280],
            "TakeProfitTicks": [80, 200, 320, 440, 560],
        },
        "stage1_ES": {
            "StopLossTicks": [8, 20, 32, 44, 56],
            "TakeProfitTicks": [16, 40, 64, 88, 112],
        },
        "alpha": (
            "The last bar must cross MACD(12,26,9) through its average, upward for a long or "
            "downward for a short. Both sides require ADX(14) above 25 and above its value two "
            "bars ago."
        ),
        "notes": (
            "Use the 33-minute plan "
            "(/mnt/data/ats-strategies/data/ocr/eaffc429ac965fd973865f9ff8d60755bdc79e524c4652489ee7ebc0a77bf37a.txt:4) "
            "with the June back-test's stop and target off. The table does not publish a complete "
            "forward-slot panel. Remaining baseline values use replica defaults. DefaultQuantity "
            "is one "
            "(/mnt/data/ats-strategies-backtests/2026-11-24-replication/Strategy4Enhanced/Strategy4EnhancedIndep.cs:59) "
            "with no results-based sizing. Keep the entry comparisons and long permission fixed, "
            "disable both currency gates, drawdown and trailing, and enable the trade cap and both "
            "brackets for the grid. ES distances are one fifth of NQ. The DateTime endpoints take "
            "scalar values in mkqueue. The filter toggle tests unrestricted entries and the "
            "specified CT window."
        ),
    },
    {
        "id": "4455",
        "rank": 11,
        "cls": "Strategy4455Indep",
        "source": "/mnt/data/ats-strategies-backtests/2026-11-24-replication/Strategy4455/Strategy4455Indep.cs",
        "bar_value": 33,
        "roots": ["NQ", "ES"],
        "baseline": {
            "MACDFast": 12,
            "MACDSlow": 26,
            "MACDSmooth": 9,
            "CrossoverBars": 2,
            "UseMACDExit": True,
            "UseDailyProfitTarget": False,
            "DailyProfitTarget": 2000.0,
            "UseDailyStopLoss": False,
            "DailyStopLoss": 1000.0,
            "UseMaxDailyTrades": False,
            "MaxDailyTrades": 10,
            "UseDrawdownLimit": False,
            "MaxDrawdownPercent": 5.0,
            "ADXPeriod": 14,
            "ADXThreshold": 25.0,
            "RSSPeriod": 10,
            "RSSSmooth": 40,
            "RSSSignal": 5,
            "DSPeriod": 10,
            "DSUpperThreshold": 90.0,
            "DSLowerThreshold": 10.0,
            "UseADXFilter": True,
            "UseDoubleStochFilter": True,
            "RequireAllFilters": True,
            "AllowLongs": True,
            "AllowShorts": True,
            "UseSessionFilter": False,
            "SessionStartTime": "08:30:00",
            "SessionEndTime": "15:00:00",
            "UseWeekFilter": False,
            "TradeWeek1": True,
            "TradeWeek2": True,
            "TradeWeek3": True,
            "TradeWeek4": True,
            "TradeWeek5": True,
            "UseStopLoss": False,
            "StopLossTicks": 40,
            "UseTakeProfit": False,
            "TakeProfitTicks": 80,
            "UseTrailingStop": False,
            "TrailActivationTicks": 30,
            "TrailStepTicks": 10,
        },
        "baseline_source": "/mnt/data/ats-strategies/content/strategy-descriptions/2026-06-11-automated-trading-strategies-4-enhanced/index.md:252",
        "clock_note": (
            "The June 33-minute design specifies no clock "
            "(/mnt/data/ats-strategies/data/ocr/eaffc429ac965fd973865f9ff8d60755bdc79e524c4652489ee7ebc0a77bf37a.txt:4,8). "
            "The replica uses the platform clock "
            "(/mnt/data/ats-strategies/independent-strategies/Strategy4455Indep.md:45) and the "
            "replay is explicitly Central "
            "(/mnt/data/ats-strategies/independent-strategies/replica/Strategy4455/FINDINGS.md:21). "
            "The session gate is off in the reference. The stage-one evening window is 17:00–22:00 "
            "CT."
        ),
        "fixed": {
            "MACDFast": 12,
            "MACDSlow": 26,
            "MACDSmooth": 9,
            "ADXPeriod": 14,
            "ADXThreshold": 25.0,
            "RSSPeriod": 10,
            "RSSSmooth": 40,
            "RSSSignal": 5,
            "DSPeriod": 10,
            "DSUpperThreshold": 90.0,
            "DSLowerThreshold": 10.0,
            "CrossoverBars": 2,
            "UseADXFilter": True,
            "UseDoubleStochFilter": True,
            "RequireAllFilters": True,
            "UseDailyStopLoss": False,
            "UseDailyProfitTarget": False,
            "UseDrawdownLimit": False,
            "UseTrailingStop": False,
            "AllowLongs": True,
            "UseStopLoss": True,
            "UseTakeProfit": True,
            "UseMaxDailyTrades": True,
            "SessionStartTime": "17:00:00",
            "SessionEndTime": "22:00:00",
        },
        "stage1": {
            "AllowShorts": [False, True],
            "UseSessionFilter": [False, True],
            "MaxDailyTrades": [1, 3, 5],
            "StopLossTicks": [40, 100, 160, 220, 280],
            "TakeProfitTicks": [80, 200, 320, 440, 560],
            "UseMACDExit": [False, True],
        },
        "stage1_ES": {
            "StopLossTicks": [8, 20, 32, 44, 56],
            "TakeProfitTicks": [16, 40, 64, 88, 112],
        },
        "alpha": (
            "A MACD(12,26,9) cross within two bars requires both ADX(14) above 25 and rising "
            "versus two bars ago, and double stochastic(10) on RSS(10,40,5) at least 90 for a long "
            "or at most 10 for a short. The ADX trend test applies to both directions."
        ),
        "notes": (
            "Use the 33-minute plan "
            "(/mnt/data/ats-strategies/data/ocr/eaffc429ac965fd973865f9ff8d60755bdc79e524c4652489ee7ebc0a77bf37a.txt:4) "
            "with the June back-test's stop and target off. The table does not publish a complete "
            "forward-slot panel. Remaining baseline values use replica defaults. DefaultQuantity "
            "is one "
            "(/mnt/data/ats-strategies-backtests/2026-11-24-replication/Strategy4455/Strategy4455Indep.cs:63) "
            "with no results-based sizing. Keep the entry comparisons and long permission fixed, "
            "disable both currency gates, drawdown and trailing, and enable the trade cap and both "
            "brackets for the grid. ES distances are one fifth of NQ. The DateTime endpoints take "
            "scalar values in mkqueue. The filter toggle tests unrestricted entries and the "
            "specified CT window."
        ),
    },
    {
        "id": "133",
        "rank": 12,
        "cls": "Strategy133Indep",
        "source": "/mnt/data/ats-strategies-backtests/2026-11-24-replication/Strategy133/Strategy133Indep.cs",
        "bar_value": 27,
        "roots": ["NQ", "ES"],
        "baseline": {
            "Direction": "Both",
            "BollingerPeriod": 20,
            "BollingerStdDev": 1.5,
            "BandwidthLookback": 100,
            "IceThresholdPct": 100.0,
            "UseKeltnerSqueeze": False,
            "KeltnerPeriod": 20,
            "KeltnerMultiplier": 1.5,
            "IceMinBars": 1,
            "UseKeltnerUpper": False,
            "UseKeltnerLower": False,
            "UseRSIFilter": False,
            "RSIPeriod": 14,
            "RSIOverbought": 70.0,
            "RSIOversold": 30.0,
            "UseDailyBias": False,
            "UseFrostDepth": False,
            "FrostATRPeriod": 14,
            "FrostThreshold": 35.0,
            "UseSonar": False,
            "SonarLookback": 20,
            "SonarMinPings": 2,
            "UseIceIntegrity": False,
            "IntegrityLookback": 8,
            "UseWickFilter": False,
            "MinWickPct": 40.0,
            "TradingStartTime": 2145,
            "TradingEndTime": 0,
            "FlattenTime": 1500,
            "UseSeasonalFilter": False,
            "SeasonalThresholdPct": 40.0,
            "OrderQuantity": 1,
            "LimitOffsetTicks": 4,
            "ReentryBars": 2,
            "StopOffsetTicks": 16,
            "Target1Pct": 40.0,
            "UseMidBandExit": True,
            "UseTrailOnRunner": False,
            "TrailStopTicks": 16,
            "MaxDailyLoss": 0.0,
            "MaxDailyTrades": 0,
            "ShowIceBackground": True,
            "ShowHoleMarkers": True,
            "ShowFillArrows": True,
            "ShowBollingerBands": True,
            "EnableAlerts": True,
        },
        "baseline_source": "/mnt/data/ats-strategies/strategies/strategy-133.md:39",
        "clock_note": (
            "The July portfolio gives 21:45–00:00 CT "
            "(/mnt/data/ats-strategies/downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:2,39). "
            "The 27-minute listing supplies no window. The grid carries over the July Central "
            "times without conversion."
        ),
        "fixed": {
            "Direction": "Both",
            "OrderQuantity": 1,
            "BollingerPeriod": 20,
            "BollingerStdDev": 1.5,
            "BandwidthLookback": 100,
            "IceThresholdPct": 100.0,
            "IceMinBars": 1,
            "LimitOffsetTicks": 4,
            "UseKeltnerSqueeze": False,
            "UseKeltnerUpper": False,
            "UseKeltnerLower": False,
            "UseRSIFilter": False,
            "UseDailyBias": False,
            "UseFrostDepth": False,
            "UseSonar": False,
            "UseIceIntegrity": False,
            "UseWickFilter": False,
            "UseSeasonalFilter": False,
            "UseTrailOnRunner": False,
            "ReentryBars": 2,
            "MaxDailyLoss": 0.0,
        },
        "stage1": {
            "TradingStartTime": [200, 830, 1700, 2145],
            "TradingEndTime": [0, 825, 1500, 2200],
            "StopOffsetTicks": [16, 32, 48],
            "Target1Pct": [20, 40, 60],
            "UseMidBandExit": [False, True],
            "MaxDailyTrades": [0, 3, 6],
        },
        "stage1_ES": {
            "StopOffsetTicks": [3, 6, 9],
            "Target1Pct": [4, 8, 12],
        },
        "alpha": (
            "With qualifying Bollinger bandwidth, buy a wick within four ticks of the lower band "
            "or sell a wick within four ticks of the upper band. Exactly one side must qualify."
        ),
        "notes": (
            "The NQ 27-minute book row supplies only the instrument and bar. The MNQ 150-tick "
            "recipe supplies the reference hours, and replica defaults supply the remaining panel "
            "values "
            "(/mnt/data/ats-strategies/independent-strategies/Strategy133Indep.md:13-32,48). Keep "
            "both directions, Bollinger settings and the four-tick entry offset on both roots. "
            "Quantity stays at one and there is no sizing feedback. All unsupported filters and "
            "runner trailing stay off and ReentryBars stays at two (strategy source:282-285). "
            "MaxDailyLoss=0 disables the dollar guard. MaxDailyTrades=0 permits unlimited entries. "
            "Target1Pct is a tick distance despite its name. End-before-start windows cross "
            "midnight. An in-window 15:00 flatten clips the longer windows (strategy "
            "source:246-257). The 08:25 European cutoff avoids a zero-duration pairing with the "
            "08:30 US start."
        ),
    },
    {
        "id": "101v2",
        "rank": 14,
        "cls": "Strategy101v2Indep",
        "source": "/mnt/data/ats-strategies/independent-strategies/Strategy101v2Indep.cs",
        "bar_value": 90,
        "roots": ["NQ", "ES"],
        "baseline": {
            "TradeDirection": "Both",
            "RiskPerTradePoints": 10,
            "RewardToRiskRatio": 2.0,
            "DailyLossLimit": 600.0,
            "MaxDailyTrades": 4,
            "ConsistencyTarget": 40.0,
            "MaxConsecutiveLosses": 3,
            "MinTimeBetweenTrades": 15,
            "TrailingStopTrigger": 1.0,
            "TrailingStopDistance": 0.75,
            "TrailingDrawdownLimit": 2000.0,
            "EMA8Period": 8,
            "EMA21Period": 21,
            "EMA55Period": 55,
            "RSIPeriod": 14,
            "VolumeThreshold": 1.2,
        },
        "baseline_source": "/mnt/data/ats-strategies/content/strategy-descriptions/2026-05-12-strategy-101v2-using-ai-to-develop/index.md:59",
        "clock_note": (
            "The May 2026 reference uses Central platform time. Its hard-coded 09:30–15:50 CT gate "
            "has no adjustable clock fields "
            "(/mnt/data/ats-strategies/independent-strategies/Strategy101v2Indep.md:40-41)."
        ),
        "fixed": {
            "TradeDirection": "Both",
            "EMA8Period": 8,
            "EMA21Period": 21,
            "EMA55Period": 55,
            "RSIPeriod": 14,
            "VolumeThreshold": 1.2,
        },
        "stage1": {
            "RiskPerTradePoints": [10, 15, 20, 25],
            "RewardToRiskRatio": [1.0, 2.0, 3.0, 4.0],
            "TrailingStopTrigger": [0.5, 1.0, 1.5],
            "TrailingStopDistance": [0.25, 0.75, 1.25],
            "DailyLossLimit": [300.0, 600.0, 900.0],
            "TrailingDrawdownLimit": [2000.0, 5000.0, 8000.0],
        },
        "stage1_ES": {
            "RiskPerTradePoints": [5],
            "DailyLossLimit": [250.0, 500.0, 750.0],
        },
        "alpha": (
            "Long requires EMA8 > EMA21 > EMA55, a rising close above VWAP, RSI strictly between "
            "40 and 70, and volume above 1.2 times the prior bar. Short reverses trend, close and "
            "momentum comparisons, uses RSI between 30 and 60, and keeps the same volume test."
        ),
        "notes": (
            "The author ran the defaults and selected 90 minutes at "
            "/mnt/data/ats-strategies/content/strategy-descriptions/2026-05-12-strategy-101v2-using-ai-to-develop/index.md:61. "
            "Preserve both directions and all entry inputs. The inherited platform "
            "DefaultQuantity=1 at strategy source:137 is passed unchanged to both entry methods "
            "(:343,363). There is no sizing feedback and mkqueue cannot send this inherited "
            "property. The 5–25-point range (:505) clips every ES value at the five-point minimum "
            "after 0.2 scaling. Reward, trigger and trail factors multiply the selected point "
            "risk. One-contract daily loss and cumulative peak drawdown are gridded in dollars. "
            "The stop spans $200–500 NQ and is $250 ES before slippage. Dollar guards constrain "
            "the micros differently if copied in dollars. Their native minimums are $200 daily and "
            "$500 drawdown (:515,551). The class needs the open VWAP indicator "
            "(/mnt/data/ats-strategies/independent-strategies/Strategy101v2Indep.md:46-48)."
        ),
    },
    {
        "id": "120a Enhanced (July)",
        "rank": 15,
        "cls": "Strategy120aEnhIndep",
        "source": "/mnt/data/ats-strategies-backtests/2026-11-24-replication/round2/R2_NG/Strategy120aEnhIndep.cs",
        "bar_value": 60,
        "roots": ["NQ", "ES"],
        "baseline": {
            "AtrPeriod": 14,
            "StopAtrMult": 4.0,
            "TargetAtrMult": 1.5,
            "MaxBarsInTrade": 5,
            "EntryHour": 8,
            "EntryMinute": 30,
            "EnableLong": True,
            "EnableShort": False,
            "FallbackStopTicks": 640,
            "FallbackTargetTicks": 240,
            "EnableRegimeFilter": False,
            "RegimeEmaPeriod": 50,
        },
        "baseline_source": "/mnt/data/ats-strategies/downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:65",
        "clock_note": (
            "The July CT roster lists an all-session schedule "
            "(/mnt/data/ats-strategies/downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:2,65). "
            "The primary Enhanced panel uses 08:30 CT "
            "(/mnt/data/ats-strategies/independent-strategies/Strategy120aEnhIndep.md:41), "
            "matching the June cash-open instruction of 09:30 ET "
            "(/mnt/data/ats-strategies/content/strategy-descriptions/2026-06-21-automated-trading-strategy-120-this/index.md:177-179)."
        ),
        "fixed": {
            "MaxBarsInTrade": 5,
            "EntryHour": 8,
            "EntryMinute": 30,
            "EnableLong": True,
            "EnableShort": False,
            "EnableRegimeFilter": False,
            "RegimeEmaPeriod": 50,
        },
        "stage1": {
            "AtrPeriod": [7, 14, 21],
            "StopAtrMult": [1.0, 2.5, 4.0, 5.5, 7.0],
            "TargetAtrMult": [0.5, 1.0, 1.5, 2.0, 2.5],
            "FallbackStopTicks": [320, 480, 640, 800],
            "FallbackTargetTicks": [240],
        },
        "stage1_ES": {
            "FallbackStopTicks": [64, 96, 128, 160],
            "FallbackTargetTicks": [48],
        },
        "alpha": (
            "Enter long from flat once per calendar date when two consecutive closes on that date "
            "cross 08:30 CT, with the previous close before the threshold and the current close at "
            "or after it."
        ),
        "notes": (
            "The July roster supplies the schedule and bar size. The primary replica panel "
            "supplies the remaining values, including the 08:30 clock, long side and brackets "
            "(/mnt/data/ats-strategies/independent-strategies/Strategy120aEnhIndep.md:41-48). The "
            "class sets strategy DefaultQuantity to one. MaxBarsInTrade, EnableShort and the EMA "
            "regime controls are inactive and retain their panel values. The clock and long "
            "permission define the opening rule. There is no outcome-based sizing or daily dollar "
            "limit. After ATR warms up, stop and target multiples operate on each instrument’s own "
            "ATR at the signal close. FallbackStopTicks varies only during startup, so some "
            "settings can tie. The startup target stays at 240 NQ ticks or 48 ES ticks. Both "
            "fallback distances are measured from the fill."
        ),
    },
    {
        "id": "3 Enhanced (February)",
        "rank": 20,
        "cls": "Strategy3EnhancedIndep",
        "source": "/mnt/data/ats-strategies-backtests/2026-11-24-replication/round2/R2_3Enh/Strategy3EnhancedIndep.cs",
        "bar_value": 88,
        "roots": ["NQ", "ES"],
        "baseline": {
            "PFEPeriod": 14,
            "PFESmoothing": 10,
            "UseStopLoss": True,
            "StopLossTicks": 40,
            "UseTakeProfit": True,
            "TakeProfitTicks": 80,
            "MaxDailyTrades": 20,
            "DailyLossLimit": 1000.0,
            "UseWinStreakPause": True,
            "WinStreakPauseAfter": 3,
            "UseSessionFilter": True,
            "UseVolExpansionFilter": False,
            "VolExpansionThreshold": 1.3,
            "UseThinAirFilter": False,
            "ThinAirPriceMoveMult": 1.2,
            "ThinAirVolumeRatio": 0.8,
            "UseTrendCompression": False,
            "TrendCompPFEMin": 0.5,
            "TrendCompATRMax": 1.0,
            "UseStopCascade": False,
            "CascadeBarRangeMult": 2.0,
            "CascadeRetracementMin": 0.5,
            "ShowSessionBackground": True,
            "ShowVolRegimeOnBars": True,
            "ShowEntryArrows": True,
            "ShowStatusOverlay": True,
            "ShowColorLegend": True,
            "ShowBarLabels": True,
        },
        "baseline_source": "/mnt/data/ats-strategies/content/strategy-descriptions/2026-02-26-can-an-automated-trading-strategy/index.md:154",
        "clock_note": (
            "The February schedule lists the 02:00 through 16:00 windows "
            "(/mnt/data/ats-strategies/content/strategy-descriptions/2026-02-26-can-an-automated-trading-strategy/index.md:154-164). "
            "The replica documents these signal-bar times as US Central "
            "(/mnt/data/ats-strategies/independent-strategies/Strategy3EnhancedIndep.md:13-25). "
            "The session gate is compiled into the open replica and takes no clock inputs."
        ),
        "fixed": {
            "PFEPeriod": 14,
            "PFESmoothing": 10,
            "UseStopLoss": True,
            "UseTakeProfit": True,
            "UseWinStreakPause": True,
            "WinStreakPauseAfter": 3,
            "UseSessionFilter": True,
            "UseVolExpansionFilter": False,
            "VolExpansionThreshold": 1.3,
            "UseThinAirFilter": False,
            "ThinAirPriceMoveMult": 1.2,
            "ThinAirVolumeRatio": 0.8,
            "UseTrendCompression": False,
            "TrendCompPFEMin": 0.5,
            "TrendCompATRMax": 1.0,
            "UseStopCascade": False,
            "CascadeBarRangeMult": 2.0,
            "CascadeRetracementMin": 0.5,
            "ShowSessionBackground": True,
            "ShowVolRegimeOnBars": True,
            "ShowEntryArrows": True,
            "ShowStatusOverlay": True,
            "ShowColorLegend": True,
            "ShowBarLabels": True,
        },
        "stage1": {
            "StopLossTicks": [40, 80, 120, 160],
            "TakeProfitTicks": [80, 160, 240, 320],
            "MaxDailyTrades": [2, 4, 6, 8, 20],
            "DailyLossLimit": [250.0, 500.0, 750.0, 1000.0],
        },
        "stage1_ES": {
            "StopLossTicks": [8, 16, 24, 32],
            "TakeProfitTicks": [16, 32, 48, 64],
            "DailyLossLimit": [125.0, 250.0, 375.0, 500.0],
        },
        "alpha": (
            "A rising close-based PFE(14,10) requests a long, and a flat or falling PFE requests a "
            "short. The fixed Central session matrix determines which direction may enter or "
            "reverse."
        ),
        "notes": (
            "The February post omits bar size. Use the primary audited NQ 88-minute setup and "
            "platform strategy quantity one "
            "(/mnt/data/ats-strategies/independent-strategies/Strategy3EnhancedIndep.md:58-59). "
            "Keep PFE, session permissions, both bracket switches, and the three-win live-only "
            "pause at the audited values. Chart controls and the four optional regime filters are "
            "inert "
            "(/mnt/data/ats-strategies/independent-strategies/Strategy3EnhancedIndep.md:38-43). "
            "Entries take the inherited Analyzer quantity (strategy source:223,225). "
            "DailyLossLimit grids realized dollars per contract from $250 to "
            "$1,000 on NQ and $125 to $500 on ES. At one micro, an equal risk limit measured in "
            "ticks corresponds to one tenth of the winning mini dollar cap. The replica follows "
            "the basket runs where the archived ES single-market result differs "
            "(/mnt/data/ats-strategies/independent-strategies/Strategy3EnhancedIndep.md:130-137)."
        ),
    },
    {
        "id": "3 Enhanced (July)",
        "rank": 21,
        "cls": "Strategy3EnhJulyIndep",
        "source": "/mnt/data/ats-strategies-backtests/2026-11-24-replication/Strategy3EnhJuly/Strategy3EnhJulyIndep.cs",
        "bar_value": 32,
        "roots": ["NQ", "ES"],
        "baseline": {
            "EnableTimeFilter": True,
            "StartTime": 10000,
            "EndTime": 13000,
            "FlattenAtWindowEnd": True,
            "Quantity": 1,
            "Direction": "Both",
            "UseStopLoss": False,
            "StopLossTicks": 40,
            "UseTakeProfit": False,
            "TakeProfitTicks": 80,
            "PFEPeriod": 14,
            "PFESmoothing": 10,
        },
        "baseline_source": "/mnt/data/ats-strategies/downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:17",
        "clock_note": (
            "The July table specifies US Central "
            "(/mnt/data/ats-strategies/downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:2) "
            "and gives the 01:00–01:30 window on NQ 32-minute bars "
            "(/mnt/data/ats-strategies/downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:17). "
            "All candidate starts and ends use that same clock."
        ),
        "fixed": {
            "EnableTimeFilter": True,
            "FlattenAtWindowEnd": True,
            "Quantity": 1,
            "Direction": "Both",
            "PFEPeriod": 14,
            "PFESmoothing": 10,
            "UseStopLoss": True,
            "UseTakeProfit": True,
        },
        "stage1": {
            "StartTime": [10000, 20000, 83000, 170000],
            "EndTime": [13000, 82959, 150000, 220000],
            "StopLossTicks": [40, 80, 120, 160, 200],
            "TakeProfitTicks": [80, 160, 240, 320, 400],
        },
        "stage1_ES": {
            "StopLossTicks": [8, 16, 24, 32, 40],
            "TakeProfitTicks": [16, 32, 48, 64, 80],
        },
        "alpha": (
            "On an eligible bar close, rising PFE(14,10) requests a long and flat or falling PFE "
            "requests a short. An opposite signal can reverse the held position."
        ),
        "notes": (
            "Use one fixed contract, both directions and the published PFE lengths. The "
            "FlattenAtWindowEnd panel value is inert. A position can survive the window. The "
            "audited setup had both optional brackets disabled. Enabled brackets use the open "
            "replica’s managed exits and lack a matching archived comparison "
            "(/mnt/data/ats-strategies/independent-strategies/Strategy3EnhJulyIndep.md:27-29). "
            "Stage one enables both brackets so each distance can affect exits. The separate "
            "baseline reproduces the unbracketed panel settings. Start and end combinations "
            "cover Europe, US cash and the evening. A European cutoff of 08:29:59 excludes "
            "the 08:30 close. Pairing that cutoff with an 08:30 start admits all whole-minute "
            "closes. There is no daily dollar cap or size escalation."
        ),
    },
    {
        "id": "120a (June)",
        "rank": 22,
        "cls": "Strategy120aIndep",
        "source": "/mnt/data/ats-strategies/independent-strategies/Strategy120aIndep.cs",
        "bar_value": 60,
        "roots": ["NQ", "ES"],
        "baseline": {
            "EntryHour": 8,
            "EntryMinute": 30,
            "AtrPeriod": 14,
            "StopAtrMult": 4.0,
            "TargetAtrMult": 1.5,
            "FallbackStopTicks": 640,
            "FallbackTargetTicks": 240,
            "EnableLong": True,
        },
        "baseline_source": "/mnt/data/ats-strategies/content/strategy-descriptions/2026-06-21-automated-trading-strategy-120-this/index.md:185",
        "clock_note": (
            "The June recipe explicitly gives 09:30 ET and its platform-clock equivalent, 08:30 CT "
            "(/mnt/data/ats-strategies/content/strategy-descriptions/2026-06-21-automated-trading-strategy-120-this/index.md:177-179). "
            "EntryHour=8 and EntryMinute=30 implement that conversion."
        ),
        "fixed": {
            "EntryHour": 8,
            "EntryMinute": 30,
            "EnableLong": True,
        },
        "stage1": {
            "AtrPeriod": [7, 14, 21],
            "StopAtrMult": [1.0, 2.5, 4.0, 5.5, 7.0],
            "TargetAtrMult": [0.5, 1.0, 1.5, 2.0, 2.5],
            "FallbackStopTicks": [320, 480, 640, 800],
            "FallbackTargetTicks": [240],
        },
        "stage1_ES": {
            "FallbackStopTicks": [64, 96, 128, 160],
            "FallbackTargetTicks": [48],
        },
        "alpha": (
            "When flat on an unused calendar date, enter long on the first eligible close at or "
            "after 08:30 CT. An evening close on a new trading session can satisfy the same "
            "calendar-date test."
        ),
        "notes": (
            "Use Analyzer strategy order quantity one on every instrument, including micros. "
            "EnterLong delegates to platform quantity and the replica has no quantity input. The "
            "June coverage chart used ten micros per entry "
            "(/mnt/data/ats-strategies/data/ocr/091de9f5538573d82122cdd94882737594f604acb71119afbdf59ce86a13f0a1.txt:5,12). "
            "Replica panel brackets supplement the published 60-minute setup "
            "(/mnt/data/ats-strategies/independent-strategies/Strategy120aIndep.md:33-37). The "
            "clock and long permission define the opening rule. There is no outcome-based sizing "
            "or daily dollar limit. After ATR warms up, stop and target multiples operate on each "
            "instrument’s own ATR at the signal close. FallbackStopTicks varies only during "
            "startup, so some settings can tie. The startup target stays at 240 NQ ticks or 48 ES "
            "ticks. Both fallback distances are measured from the fill."
        ),
    },
    {
        "id": "131",
        "rank": 25,
        "cls": "Strategy131Indep",
        "source": "/mnt/data/ats-strategies-backtests/2026-11-24-replication/round4/R4_131/Strategy131Indep.cs",
        "bar_value": 5,
        "roots": ["NQ", "ES"],
        "baseline": {
            "EnableTimeFilter": True,
            "StartTime": 213000,
            "EndTime": 13000,
            "FlattenAtWindowEnd": True,
            "Quantity": 1,
            "Direction": "Both",
            "InitialStopTicks": 200,
            "TrailTriggerTicks": 200,
            "TrailDistanceTicks": 200,
            "ForcePeriod": 14,
            "MacdFast": 12,
            "MacdSlow": 26,
            "MacdSignal": 9,
            "AdxPeriod": 14,
            "AdxThreshold": 30.0,
            "RequireOppositeDelta": True,
        },
        "baseline_source": "/mnt/data/ats-strategies/downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:34",
        "clock_note": (
            "The July roster specifies US Central "
            "(/mnt/data/ats-strategies/downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:2) "
            "and gives 21:30–01:30 for NQ "
            "(/mnt/data/ats-strategies/downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:34-35). "
            "The overnight and daytime alternatives are expressed in Central."
        ),
        "fixed": {
            "EnableTimeFilter": True,
            "Quantity": 1,
            "Direction": "Both",
            "ForcePeriod": 14,
            "MacdFast": 12,
            "MacdSlow": 26,
            "MacdSignal": 9,
            "AdxPeriod": 14,
            "AdxThreshold": 30.0,
            "RequireOppositeDelta": True,
        },
        "stage1": {
            "StartTime": [20000, 83000, 170000, 213000],
            "EndTime": [13000, 83000, 150000, 220000],
            "FlattenAtWindowEnd": [False, True],
            "InitialStopTicks": [100, 200, 300],
            "TrailTriggerTicks": [100, 200, 300],
            "TrailDistanceTicks": [100, 200, 300],
        },
        "stage1_ES": {
            "InitialStopTicks": [20, 40, 60],
            "TrailTriggerTicks": [20, 40, 60],
            "TrailDistanceTicks": [20, 40, 60],
        },
        "alpha": (
            "Enter long from flat when prior Force and MACD are positive and rising, the prior "
            "close rose, prior ADX is at least 30, and the last change between two earlier "
            "in-window closes was negative. Shorts reverse the directional comparisons and keep "
            "the ADX threshold."
        ),
        "notes": (
            "Use one fixed contract, both directions and the reference Force, MACD, ADX and "
            "opposite-delta tests. Changing the clock also changes the delta history. Start/end "
            "pairs include the reference, Europe 02:00–08:30, US cash, evening and overnight "
            "combinations. Equal endpoints admit the entire session (strategy source:144). "
            "The author used five-minute Volumetric bars. Plain five-minute OHLCV "
            "had archived parity at the recorded settings, and six delta-off probes produced extra "
            "trades (/mnt/data/ats-strategies/independent-strategies/Strategy131Indep.md:3). There "
            "is no daily dollar limit or size escalation."
        ),
    },
]


# All 31 properties use combined C# attributes, which lib/props.py cannot read.
# Retain the full proposed grid here so a runner can enumerate ATS directly.
PARSER_BLOCKED = [
    {
        "id": "2 Enhanced",
        "rank": 3,
        "cls": "Strategy2EnhancedIndep",
        "source": "/mnt/data/ats-strategies-backtests/2026-11-24-replication/Strategy2Enhanced/Strategy2EnhancedIndep.cs",
        "bar_value": 36,
        "roots": ["NQ", "ES"],
        "baseline": {
            "EnableLong": True,
            "EnableShort": True,
            "UseHMMFilter": False,
            "HMMMode": "TimeAndVolatility",
            "MinRegimeScore": 0,
            "UseAdaptiveDirection": False,
            "LongBiasThreshold": 0.55,
            "UseWeekFilter": False,
            "TradeWeek1": True,
            "TradeWeek2": True,
            "TradeWeek3": True,
            "TradeWeek4": True,
            "TradeWeek5": True,
            "UseSessionFilter": False,
            "SessionStartTime": "08:30:00",
            "SessionEndTime": "15:00:00",
            "UseStopLoss": False,
            "StopLossTicks": 40,
            "UseTakeProfit": False,
            "TakeProfitTicks": 80,
            "UseTrailingStop": False,
            "TrailTriggerTicks": 30,
            "TrailStepTicks": 20,
            "UseDailyProfitTarget": False,
            "DailyProfitTarget": 1000.0,
            "UseDailyStopLoss": False,
            "DailyStopLoss": 500.0,
            "UseMaxDailyTrades": False,
            "MaxDailyTrades": 10,
            "UseDrawdownLimit": False,
            "MaxDrawdownPercent": 5.0,
        },
        "baseline_source": "/mnt/data/ats-strategies/content/newsletter/2026-01-08-automated-trading-strategy-2-updated/index.md:135",
        "clock_note": (
            "The January 2026 author baseline disables the session filter. The replica documents "
            "08:30–15:00 Central "
            "(/mnt/data/ats-strategies/independent-strategies/Strategy2EnhancedIndep.md:61). The "
            "proposed grid uses that platform time unchanged."
        ),
        "fixed": {
            "UseDailyStopLoss": False,
            "UseDailyProfitTarget": False,
            "UseDrawdownLimit": False,
            "UseTrailingStop": False,
            "UseHMMFilter": False,
            "UseAdaptiveDirection": False,
            "EnableLong": True,
            "UseStopLoss": True,
            "UseTakeProfit": True,
            "UseMaxDailyTrades": True,
        },
        "stage1": {
            "EnableShort": [False, True],
            "UseSessionFilter": [False, True],
            "MaxDailyTrades": [1, 3, 5],
            "StopLossTicks": [40, 100, 160, 220, 280],
            "TakeProfitTicks": [80, 200, 320, 440, 560],
        },
        "stage1_ES": {
            "StopLossTicks": [8, 20, 32, 44, 56],
            "TakeProfitTicks": [16, 40, 64, 88, 112],
        },
        "alpha": (
            "Buy with MACD(12,26,9) at or above its average when ADX(14) crosses above ADXR(10,14) "
            "in one bar. Sell with MACD at or below its average on the downward ADX/ADXR cross."
        ),
        "notes": (
            "The January post calls for all filters off as the starting point. Both NQ 36-minute "
            "verified runs used the supported configuration "
            "(/mnt/data/ats-strategies/independent-strategies/Strategy2EnhancedIndep.md:47). The "
            "36-minute Volatility Only result at "
            "/mnt/data/ats-strategies/content/newsletter/2026-01-08-automated-trading-strategy-2-updated/index.md:127 "
            "requires HMM. The four configuration-error switches stay off. DefaultQuantity is one "
            "with no sizing overlay "
            "(/mnt/data/ats-strategies-backtests/2026-11-24-replication/Strategy2Enhanced/Strategy2EnhancedIndep.cs:65,107). "
            "The proposed grid enables both tick brackets and the trade count, keeps longs on, and "
            "disables both daily currency gates. The DateTime bounds take one window per "
            "specification. The published HMM result is outside this replica's supported settings."
        ),
    },
]


SKIPPED = [
    {
        "rank": 5, "id": "132",
        "reason": "Spec-only replica with no directional entry predicate.",
        "data_needed": "The published windowed recipe uses 5-minute Volumetric bars. "
                       "The input needed to reproduce the original engine is unresolved.",
    },
    {
        "rank": 13, "id": "121A",
        "reason": "The entry reads full-bar and since-low delta.",
        "data_needed": "1,000-tick Order Flow+ Volumetric bars, BidAsk delta, one tick per level.",
    },
    {
        "rank": 16, "id": "121C",
        "reason": "The entry reads full-bar and since-low delta.",
        "data_needed": "5-minute Order Flow+ Volumetric bars, BidAsk delta, one tick per level.",
    },
    {
        "rank": 17, "id": "121B",
        "reason": "The entry reads full-bar and since-low delta.",
        "data_needed": "5-minute Order Flow+ Volumetric bars, BidAsk delta, one tick per level.",
    },
    {
        "rank": 18, "id": "112",
        "reason": "Partial replica. The magnitude and direction calculation remains unresolved.",
        "data_needed": "Ticks for the 90-second and Range 36 setups. The 2-minute audit can use minute history.",
    },
    {
        "rank": 19, "id": "1 Enhanced",
        "reason": "Partial replica. The gate comparisons diverged.",
        "data_needed": "35-minute history for the published setup. The outstanding issue is signal parity.",
    },
    {
        "rank": 23, "id": "120b",
        "reason": "Requires a secondary provider daily series. Parity only extends to the reference error.",
        "data_needed": "60-minute primary bars plus completed provider Day(1) bars.",
    },
    {
        "rank": 24, "id": "120c",
        "reason": "Requires a secondary provider daily series. Parity only extends to the reference error.",
        "data_needed": "60-minute primary bars plus completed provider Day(1) bars.",
    },
    {
        "rank": 26, "id": "Auction Translator v1",
        "reason": "Chart indicator that reads bid/ask volume by price.",
        "data_needed": "5-minute Order Flow+ Volumetric bars, BidAsk delta, one tick per level.",
    },
    {
        "rank": 27, "id": "Auction Translator v2",
        "reason": "Chart indicator that reads bid/ask volume by price.",
        "data_needed": "5-minute Order Flow+ Volumetric bars, BidAsk delta, one tick per level.",
    },
    {
        "rank": 28, "id": "Bar Frequency Curve",
        "reason": "Chart indicator that adds eight secondary tick series.",
        "data_needed": "5-minute primary plus tick history for 50/100/200/300/500/750/1,000/1,500-tick bars.",
    },
    {
        "rank": 29, "id": "SessionPfeMomentum (superseded 3)",
        "reason": "Superseded partial prototype. The February and July replicas have separate grids.",
        "data_needed": "Ordinary 30- or 60-minute bars suffice for the prototype.",
    },
    {
        "rank": 30, "id": "Strategy45Indep (superseded 4/5/4455)",
        "reason": "Superseded partial prototype. The current 4, 5 and 4455 replicas have separate grids.",
        "data_needed": "Ordinary 15-minute bars suffice for the prototype audit.",
    },
]
