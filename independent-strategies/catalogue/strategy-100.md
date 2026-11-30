# Strategy 100: the author's open-source classes

Written 2026-11-30 17:00 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

The forward-test table saved on 2026-11-17 has no deployment of this strategy number.

## Classes

### `Strategy100`

*Version:* the author's release.

Strategy100 trades crossovers of two exponential moving averages while flat and sets its stop and target from the current ATR. It checks daily profit, loss and entry-count limits on eligible primary bar closes.

- **Entry rule:** At a primary bar close, the fast EMA uses ExitEmaPeriod=5 and the slow EMA uses EntryEmaPeriod=15. A long requires fast above slow now and fast at or below slow one bar earlier. A short requires fast below slow now and fast at or above slow one bar earlier. A flat position and an entry count strictly below MaxDailyTrades are required. TradeDirection="Both" allows both market entry methods. The exact string Short blocks longs and Long blocks shorts.
- **Exits:** The class initializes the profit target and stop loss at zero ticks on data loading. Immediately after submitting a market entry, it sets a stop-market order and a limit target at absolute prices based on the signal bar close. For longs the stop is below and the target above the close. For shorts the signs reverse. The stop distance is current ATR(VolatilityPeriod=14) times RiskMultiple=0.6, and the target distance is that result times RewardMultiple=1.5. With MaxDailyLoss=500 and DailyProfitTarget=600, daily P&L at or below −$500 or at or above $600 triggers a market exit if a position is open and blocks further entries for that date. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30. An opposite crossover or the end of the clock window has no explicit exit order.
- **Filters and limits:** With BarsRequiredToTrade=20, a primary bar must have index 20 or higher and a timestamp at or after 07:30:00 and at or before 15:15:00. Counters and latches reset on the first eligible close of a new bar timestamp date. The submission code increments tradesPerDay immediately. Reaching MaxDailyTrades=8 sets a latch without flattening the current trade. A subsequent eligible close returns before signal and P&L checks while any daily latch is set. Daily P&L combines realized strategy trades by exit date with open strategy P&L marked to the current close. The daily loss and profit checks follow the entry block.
- **Size:** Quantity starts at one. When ATR is strictly above zero and below eight points and cash value is strictly above $52,000, the class requests two contracts. ATR strictly above 25 points selects one. The code then takes the smaller of the requested size and MaxContracts=1, followed by a second cap of five contracts. All entries at the published defaults use one contract.
- **Documented set-up:** The July 9, 2025 release names NQ for all listed runs. Its two Strategy 100 rows give different start dates and supply no separate parameters. The source sets five-minute primary bars, Calculate=Calculate.OnBarClose, OrderFillResolution=OrderFillResolution.Standard and Slippage=1. The inclusive trading window is 07:30–15:15 in the platform clock. The source does not say which time zone was used for the published runs. Its defaults are TradeDirection="Both", EntryEmaPeriod=15, ExitEmaPeriod=5, VolatilityPeriod=14, RiskMultiple=0.6, RewardMultiple=1.5, MaxDailyTrades=8, MaxContracts=1, MaxDailyLoss=500 and DailyProfitTarget=600.
- **Needs:** The class uses NinjaTrader EMA and ATR. The package includes their source. AddDataSeries(BarsPeriodType.Tick, 1) requests one-tick history for the chart instrument. OnBarUpdate returns immediately for the secondary series. Position sizing reads the USD cash value and daily P&L reads SystemPerformance.AllTrades.
- **Limits:** The header lists a maximum loss limit and profit consistency as evaluation objectives. The code updates a trailing balance threshold and defines two reporting helpers, but never calls either helper from the trading logic. Only eligible primary closes can trigger the explicit daily exit. After the trade-count latch is set, subsequent closes skip that calculation for the rest of the trading date.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/newsletter/2025-07-09-llm-trading-strategies-update-plus/index.md:2-5`, `content/newsletter/2025-07-09-llm-trading-strategies-update-plus/index.md:119-127`, `downloads/README.md:184-184`, `content/newsletter/2025-07-09-llm-trading-strategies-update-plus/index.md:149-153`, `data/ocr/36826fc3583163246908c38f256ed9846496527b27e90cda8bad84ac04004ba6.txt:6-6`, `data/ocr/36826fc3583163246908c38f256ed9846496527b27e90cda8bad84ac04004ba6.txt:19-19`, `forwardtest/README.md:9-13`, `forwardtest/book.csv:1-257`, `downloads/gdrive/strategy100__1isx6xkXMVOafi7co_5o4CMd8NRNKUVp7/src/Strategies/Strategy100.cs:25-35`, `downloads/gdrive/strategy100__1isx6xkXMVOafi7co_5o4CMd8NRNKUVp7/src/Strategies/Strategy100.cs:39-86`, `downloads/gdrive/strategy100__1isx6xkXMVOafi7co_5o4CMd8NRNKUVp7/src/Strategies/Strategy100.cs:89-106`, `downloads/gdrive/strategy100__1isx6xkXMVOafi7co_5o4CMd8NRNKUVp7/src/Strategies/Strategy100.cs:108-156`, `downloads/gdrive/strategy100__1isx6xkXMVOafi7co_5o4CMd8NRNKUVp7/src/Strategies/Strategy100.cs:157-205`, `downloads/gdrive/strategy100__1isx6xkXMVOafi7co_5o4CMd8NRNKUVp7/src/Strategies/Strategy100.cs:205-245`, `downloads/gdrive/strategy100__1isx6xkXMVOafi7co_5o4CMd8NRNKUVp7/src/Strategies/Strategy100.cs:247-274`, `downloads/gdrive/strategy100__1isx6xkXMVOafi7co_5o4CMd8NRNKUVp7/src/Strategies/Strategy100.cs:277-307`, `downloads/gdrive/strategy100__1isx6xkXMVOafi7co_5o4CMd8NRNKUVp7/src/Strategies/Strategy100.cs:310-346`, `downloads/gdrive/strategy100__1isx6xkXMVOafi7co_5o4CMd8NRNKUVp7/src/Strategies/Strategy100.cs:349-386`, `downloads/gdrive/strategy100__1isx6xkXMVOafi7co_5o4CMd8NRNKUVp7/src/Indicators/@EMA.cs:11-18`, `downloads/gdrive/strategy100__1isx6xkXMVOafi7co_5o4CMd8NRNKUVp7/src/Indicators/@ATR.cs:12-19`.

**Files.** [`Strategy100.cs`](../../downloads/gdrive/strategy100__1isx6xkXMVOafi7co_5o4CMd8NRNKUVp7/src/Strategies/Strategy100.cs), [`@EMA.cs`](../../downloads/gdrive/strategy100__1isx6xkXMVOafi7co_5o4CMd8NRNKUVp7/src/Indicators/@EMA.cs), [`@ATR.cs`](../../downloads/gdrive/strategy100__1isx6xkXMVOafi7co_5o4CMd8NRNKUVp7/src/Indicators/@ATR.cs).

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 5 | 2019-01-01 to 2026-11-13 | 8,099 | -$190,865 | -2.36 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 5-minute bars; `TradeDirection=Both`, `EntryEmaPeriod=15`, `ExitEmaPeriod=5`, `VolatilityPeriod=14`, `RiskMultiple=0.6`, `RewardMultiple=1.5`, `MaxDailyTrades=8`, `MaxContracts=1`, `MaxDailyLoss=500`, `DailyProfitTarget=600`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `WindowStartTime=73000`, `WindowEndTime=151500`, `LowVolatilityAtrPoints=8`, `HighVolatilityAtrPoints=25`, `ScaleUpCashThreshold=52000`, `BaseContracts=1`, `LowVolatilityContracts=2`, `AbsoluteMaxContracts=5`, `InitialTargetTicks=0`, `InitialStopTicks=0`.
- **To know before running it:** Needs tick data: a one-tick same-instrument series is added, although OnBarUpdate processes only primary closes; the available tick history begins in late November 2025. Sizes itself: the low-ATR, higher-cash branch requests two contracts before caps; MaxContracts=1 pins all study entries to one. MNQ and MES omitted: at one tenth size the NQ reference DailyProfitTarget would be 60 dollars, below the inherited 100-dollar minimum. The ES grid would scale to 10 or 15 dollars of daily loss and 12 or 18 dollars of daily profit, below the inherited minima of 50 and 100 dollars.
- **Comparison with the author's class:** 8,099 identical trades on NQ, 5-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (1 tick). It shows that the copy is the author's class; the study's figures below come from other runs (Standard fills too, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.
