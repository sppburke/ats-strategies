# Strategy 42: the author's open-source classes

Written 2026-11-30 05:07 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-42.md`](../../strategies/strategy-42.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 42 A | NQ | Qualified | armed | 112 | 37 | 64.9 | 1.16 | $8,570 | $77 | -$18,550 |
| Strategy 42 B | ES | Qualified | armed | 113 | 59 | 50.8 | 1.12 | $5,238 | $46 | -$8,888 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, lines 51, 64). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy42_A_Enhanced`

*Version:* "Enhanced" build of the author's 2026 forward-test package (v4), deployment A.

Strategy 42 A trades MACD crosses using the relationship between the current bid, current MACD and stored cross values. Cross tracking continues outside the morning entry window, where the strategy can also flatten an open position.

- **Entry rule:** On each eligible primary update, each one-bar upward or downward cross of MACD(Close, 12, 26, 9).Default against its Avg stores that side’s current primary bid and MACD Default[0] using Convert.ToInt32. Entry tests then run independently inside both windows. On a permitted upward cross, the first long branch calls EnterLong when bid + Limitlong × TickSize exceeds the saved down-cross bid and current MACD is below the saved down-cross MACD. The second long branch separately calls EnterLong when that adjusted bid is below the rounded up-cross bid just stored and current MACD exceeds the rounded up-cross MACD just stored. Both are market entry calls. For a permitted downward cross, both short branches require bid + Limitshort × TickSize to exceed the saved up-cross bid. One branch requires current MACD strictly below the saved up-cross MACD and the other requires it strictly above. Equality triggers neither branch. Each qualifying branch calls EnterShort with a market order.
- **Exits:** The strategy registers a profit-target limit order at TP=1000 ticks and a non-simulated stop-market order at SL=1000 ticks for all entries. StopTargetHandling=StopTargetHandling.PerEntryExecution. With FlattenAtWindowEnd=true it calls ExitLong or ExitShort on any eligible update outside the wrapper window while the position is still open. Allowed opposite market entries can reverse a position. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30.
- **Filters and limits:** Calculate=Calculate.OnEachTick processes BarsInProgress 0 after CurrentBars[0] reaches 1, with BarsRequiredToTrade=20. EnableTimeFilter=true compares the current primary bar timestamp to StartTime=70000 inclusive and EndTime=110000 exclusive, on the Central platform clock. A start later than the end wraps past midnight. Disabling the wrapper bypasses its flatten branch. All four entry sets separately require the primary bar time strictly after 00:00 and strictly before 22:00. Direction=TradeDir.Both permits both sides. All five cross-tracking fields initialize to 1.
- **Size:** Quantity=1 is passed to every entry. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries apply.
- **Documented set-up:** The July 2026 Q3/Q4 table and the A source specify NQ, 86-minute bars, both directions and 07:00–11:00 US Central. The July 13 v4 comments describe Limitlong=0 and Limitshort=0 as inferred for the recorded deployment. The v4 source sets SL=1000 and TP=1000 ticks, EnableTimeFilter=true, StartTime=70000, EndTime=110000, FlattenAtWindowEnd=true, Quantity=1 and Direction=TradeDir.Both.
- **Needs:** Uses NinjaTrader’s built-in MACD on primary Close, CrossAbove, CrossBelow and GetCurrentBid(0). It adds no data series or custom indicator files. Reproducing intrabar signal changes requires tick updates and the bid values used when those updates are processed.
- **Limits:** Conversion to Int32 rounds each stored bid and MACD before comparison with the current unrounded values. An entry can compare against the initial value of 1 until the opposite cross has occurred. The forward-test book identifies the ES deployment as Strategy 42 B. The July table gives ES 83-minute bars and 17:00–21:15 US Central. The A source identifies the NQ deployment and prints a warning on other markets. The source does not say which historical tick or bid replay settings were used.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2022-02-02-strategy-42/index.md:2-5`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:4-4`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:38-44`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:2-5`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:23-24`, `strategies/strategy-42.md:33-33`, `strategies/strategy-42.md:53-53`, `forwardtest/book.csv:51-51`, `forwardtest/book.csv:64-64`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-10`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:47-47`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy42_A_Enhanced.cs:14-25`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy42_A_Enhanced.cs:29-39`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy42_A_Enhanced.cs:43-81`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy42_A_Enhanced.cs:83-105`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy42_A_Enhanced.cs:107-141`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy42_A_Enhanced.cs:143-186`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy42_A_Enhanced.cs:189-229`.

**Files.** [`Strategy42_A_Enhanced.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy42_A_Enhanced.cs).

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 forward test), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | NQ | 86 minute | 2026-07-19 to 2026-07-24 | $0 | — | $0 | 0 | `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 86 | 2019-01-01 to 2026-11-13 | 295 | $74,830 | 0.80 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 86-minute bars; `SL=1000`, `TP=1000`, `Limitlong=0`, `Limitshort=0`, `EnableTimeFilter=true`, `StartTime=70000`, `EndTime=110000`, `FlattenAtWindowEnd=true`, `Quantity=1`, `Direction=Both`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSignalPeriod=9`, `CrossLookbackBars=1`, `BaseStartHour=0`, `BaseStartMinute=0`, `BaseStartSecond=0`, `BaseEndHour=22`, `BaseEndMinute=0`, `BaseEndSecond=0`.
- **To know before running it:** Needs tick data: OnEachTick MACD crosses, bid snapshots and orders can change within a primary bar. The strategy prints a diagnostic when applied to an instrument other than NQ and continues processing.
- **Comparison with the author's class:** 295 identical trades on NQ, 86-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.

**Each-tick variant.** [`Strategy42_A_EnhancedOptimizedEachTick.cs`](../optimized-originals/Strategy42_A_EnhancedOptimizedEachTick.cs): the author's calculation mode, one contract, studied on the exported tick history (NQ 2025-12-08 to 2026-11-25, ES to 2026-11-13; market and stop orders fill at the next quote plus one adverse tick, $2.50 a side). About twelve months of one market regime: the evidence is weak by its length alone, whatever the figures say.

- **Settings:** chosen by the rule written before the search (the smaller of the two half-period scores, averaged over the neighbouring settings; the holding rule); 55-minute bars on NQ and MNQ, 55 on ES and MES; `MaxEntriesPerBar` 1.
- **NQ:** 99 trades, $183 a day, Sharpe 1.53, largest drawdown $13,670; the author's settings each tick: without a limit on entries 89 trades, −$1 a day, Sharpe −0.01, largest drawdown $37,635; with one entry a bar 86 trades, −$26 a day, Sharpe −0.21, largest drawdown $36,630.
- **ES:** 76 trades, $68 a day, Sharpe 1.42, largest drawdown $4,278; the author's settings each tick: without a limit on entries 98 trades, $22 a day, Sharpe 0.37, largest drawdown $11,015; with one entry a bar 90 trades, $27 a day, Sharpe 0.49, largest drawdown $9,148.
- **Bar length:** score of the same settings at seven neighbouring bar lengths: 52: 1.10, 53: 1.72, 54: 0.25, **55: 1.47**, 56: 1.92, 57: 0.21, 58: 1.23 (mean 1.13, lowest 0.21; the author's settings on average 0.09). **The mean over the bar lengths is the figure to expect, not the delivered length's own score**; the choice itself was made on the bar-length averages.
- **Half-period check:** the score (mean of the Sharpe ratios on NQ and ES) is 1.47 over the whole period, 2.58 in the first half and 0.50 in the second (split 2026-06-01); the author's settings score 0.18 without a limit on entries and 0.14 with one entry a bar. The same choice made on the first half alone scored 2.82 there and −0.91 in the second half, so the choice does not carry over by itself.
- **Doubled costs:** score 1.36; NQ $178 a day, ES $60 a day.
- **Concentration:** the best five days bring NQ 54% and ES 75% of the net result.
- **Fill delay:** net result a day when the strategy's own market orders fill 0.25 s (1 s) after the signal: NQ $178 ($176); ES $67 ($67) (replayed with the class's order handling; stops, targets and the session close keep their own clock).
- **Search:** 1,481 sets a market; 43.3% of them score above zero, 18.6% in both halves.
- **Port check:** 34 of 35 of NinjaTrader's trades in the comparison run (the author's settings, NQ, evaluated at bar closes, December 2025 to November 2026) are reproduced by the simulator in entry time, side and price, 34 also in the exit time.
- **Playback check:** NQ, 2026-10-19 to 2026-10-30, at the settings of an earlier choice (not the delivered ones): 3 of the 4 trades NinjaTrader's Playback made are in the simulation with the same side and an entry within 3 seconds (4 within a minute); the simulation makes 4; 3 of them leave within 3 seconds of it; gross result $975 in Playback and $875 simulated (the simulated prices of this class include one adverse tick a market or stop fill). A matched entry time is not a matched price: the gross results show the difference.
- The author's class ignores order errors (`RealtimeErrorHandling.IgnoreAllErrors`) and has no handler for a refused order: when a protective order is refused the position stays open without it.

### `Strategy42`

*Version:* the author's release.

Strategy42 compares the current bid and MACD against integer values recorded on MACD signal-line crosses to trade the slow-moving trends described in the release. Managed tick stops and targets, opposite market entries and the platform’s session-close handling can exit positions.

- **Entry rule:** On each primary bar close, test whether the MACD line on Close has crossed above or below its average in the last bar. First store the current bid and current-bar MACD for the matching cross direction, each rounded by Convert.ToInt32. Every entry compares the current bid plus Limitlong times TickSize. An upward cross submits a market buy if that adjusted bid is strictly above the stored downward-cross bid and current MACD is strictly below the stored downward-cross MACD, or if the adjusted bid is strictly below the upward-cross bid and current MACD is strictly above the upward-cross MACD. The two long tests run independently and each match calls EnterLong. The second uses upward-cross values just written on this bar. A downward cross submits a market short if the adjusted bid is strictly above the upward-cross bid and current MACD is either strictly below or strictly above the upward-cross MACD. Equality fails each respective comparison.
- **Exits:** SetProfitTarget places a profit-target limit order, measured in ticks, with TP=1000. SetStopLoss places a stop-market order, measured in ticks, with SL=1000 and its simulated-stop argument false. The class configures both in State.DataLoaded for entry executions. Both use an empty entry-signal name and StopTargetHandling=StopTargetHandling.PerEntryExecution. Opposite market entries can reverse a position. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the native session-close exit.
- **Filters and limits:** Calculate=Calculate.OnBarClose and BarsRequiredToTrade=20. The update skips nonprimary series and returns if CurrentBars[0] is below 1. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. The class has no entry clock or weekday filter. Defaults are Limitlong=-10 and Limitshort=10. Both offsets accept integers from -100 upward, but only Limitlong is read by the entry code.
- **Size:** Every market entry passes Convert.ToInt32(DefaultQuantity). The class has no separate size parameter or internal size adjustments. The release describes one contract.
- **Documented set-up:** The February 2022 release specifies 30-minute NQ bars, zero for both offsets, unlimited stop and target distances, and session-close exits. The release also reports a test on MNQ. For the March 2021 to March 2022 test, the results sheet lists 30-minute NQ bars, a 17:00 Eastern (16:00 Central) autoclose and a secondary one-tick series in the test setup. The October 2022 Mudder Report also added 39-minute MCL. In Q2 2025 the Incubator lists 31- and 55-minute NQ, 83-minute ES and 81-minute GC with Limitlong=-10 and Limitshort=10. It also lists 86-minute NQ and 76-minute GC with both offsets zero. All six rows specify SL=1000 and TP=1000 and give no entry window. In July 2026 the enhanced A/B deployments used 86-minute NQ from 07:00 to 11:00 Central and 83-minute ES from 17:00 to 21:15 Central, respectively.
- **Needs:** NinjaTrader MACD uses Close with fast period 12, slow period 26 and average smoothing 9. The archive bundles the NinjaTrader MACD source. The class calls GetCurrentBid(0) on primary bar closes and adds no data series. It does not request a tick series or intrabar signal evaluation.
- **Limits:** The release describes unlimited exits, but the source always configures finite tick distances and requires both SL and TP to be positive integers. Limitshort and PreviouscrossaboveMACDbid are unused by the entry rules. Rounding takes place before entry comparisons, so the current unrounded MACD can differ from the stored value even on the same cross. Until the first cross in each direction, the bid and MACD records for that direction retain their initial integer value of 1.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-42.md:19-32`, `strategies/strategy-42.md:53-54`, `strategies/strategy-42.md:71-78`, `content/strategy-descriptions/2022-02-02-strategy-42/index.md:2-5`, `content/strategy-descriptions/2022-02-02-strategy-42/index.md:57-74`, `content/strategy-descriptions/2022-02-02-strategy-42/index.md:102-140`, `content/strategy-descriptions/2022-02-02-strategy-42/index.md:144-148`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:60-60`, `content/the-mudder-report/2022-10-24-the-mudder-report-20-101622-102122/index.md:33-35`, `downloads/gsheet/q2-2025-incubator__16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/sheets/01-q2-2025-incubator.csv:1-2`, `downloads/gsheet/q2-2025-incubator__16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/sheets/01-q2-2025-incubator.csv:27-33`, `content/the-mudder-report/2025-09-19-the-mudder-report-q3-ended-up-154k/index.md:156-169`, `content/ats-research/2025-12-15-automated-trading-portfolio-filters/index.md:83-91`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-10`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:46-47`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy42_A_Enhanced.cs:18-29`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy42_B_Enhanced.cs:17-26`, `downloads/gdrive/copy-of-strategy-42__1ZIOt3R2FjBbP-3qZRgSx6dTBzj0qBhuO/src/Strategies/Strategy42.cs:25-48`, `downloads/gdrive/copy-of-strategy-42__1ZIOt3R2FjBbP-3qZRgSx6dTBzj0qBhuO/src/Strategies/Strategy42.cs:49-84`, `downloads/gdrive/copy-of-strategy-42__1ZIOt3R2FjBbP-3qZRgSx6dTBzj0qBhuO/src/Strategies/Strategy42.cs:87-117`, `downloads/gdrive/copy-of-strategy-42__1ZIOt3R2FjBbP-3qZRgSx6dTBzj0qBhuO/src/Strategies/Strategy42.cs:119-151`, `downloads/gdrive/copy-of-strategy-42__1ZIOt3R2FjBbP-3qZRgSx6dTBzj0qBhuO/src/Strategies/Strategy42.cs:153-177`, `downloads/gdrive/copy-of-strategy-42__1ZIOt3R2FjBbP-3qZRgSx6dTBzj0qBhuO/src/Indicators/@MACD.cs:27-58`.

**Files.** [`Strategy42.cs`](../../downloads/gdrive/copy-of-strategy-42__1ZIOt3R2FjBbP-3qZRgSx6dTBzj0qBhuO/src/Strategies/Strategy42.cs), [`@MACD.cs`](../../downloads/gdrive/copy-of-strategy-42__1ZIOt3R2FjBbP-3qZRgSx6dTBzj0qBhuO/src/Indicators/@MACD.cs).

**The author's published back-tests and sheets.**

8 rows of the author's own result sheets and posts name this class (6 forward test, 2 backtest), in 3 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 30 minute | 2021-03-01 to 2022-03-01 | $38,220 | 1.14 | -$40,665 | 329 | `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:60` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 30 | 2019-01-01 to 2026-11-13 | 3,026 | $226,500 | 0.56 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 86-minute bars; `SL=1000`, `TP=1000`, `Limitlong=0`, `Limitshort=0`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSignalPeriod=9`, `CrossLookbackBars=1`.
- **State:** installed; the trade-list comparison with the author's class is queued.

### `Strategy42_B_Enhanced`

*Version:* "Enhanced" build of the author's 2026 forward-test package (v4), deployment B.

This version looks for divergence between the bid and MACD at crosses of the MACD line and its signal average. It trades both directions during the configured Central-time window, with tick-based protective orders and optional flattening when the window ends.

- **Entry rule:** On each eligible primary-series update, the class tests the current MACD line for a cross of its signal average with a one-bar lookback. Before checking the window, it uses Convert.ToInt32 to store the current bid and MACD line in the fields for that cross direction. On an up-cross, add Limitlong × TickSize to the current bid. Submit a long market entry if the adjusted bid is above the stored down-cross bid and current MACD is below the stored down-cross MACD. A separate long test submits if the adjusted bid is below the just-stored up-cross bid and current MACD is above the just-stored up-cross MACD. On a down-cross, add Limitshort × TickSize to the current bid. Both short market-entry tests require this adjusted bid to exceed the stored up-cross bid. One requires current MACD below the stored up-cross MACD and the other requires it above. All price and MACD inequalities are strict.
- **Exits:** During State.DataLoaded the class configures a TP-tick profit target with SetProfitTarget and an SL-tick stop with SetStopLoss. The target is a limit order and the stop is a stop-market order with simulation disabled. An allowed opposite market entry can reverse a position. With FlattenAtWindowEnd=true, each outside-window update that finds an open position calls ExitLong or ExitShort for the held side. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the native session-close exit.
- **Filters and limits:** Only the primary series runs the update logic, starting when CurrentBars[0] is at least 1. BarsRequiredToTrade=20 is the native trading minimum. With EnableTimeFilter=true, the current primary bar timestamp must reach StartTime=170000 and precede EndTime=211500 on the US Central clock. When the start is later than the end, the allowed window crosses midnight. Turning the filter off bypasses the outer gate and its flatten request. A separate entry condition always requires the current primary bar time to be strictly after 00:00 and strictly before 22:00. Direction=TradeDir.Both permits both sides.
- **Size:** Quantity=1 sets the number of contracts passed to each market entry. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries limit managed entries on each side.
- **Documented set-up:** The February 2022 post specified 30-minute NQ bars, unlimited stop loss and take profit, and zero bid offsets for the original strategy. The July 2026 B deployment specifies 83-minute ES bars and 17:00–21:15 US Central. Its source defaults are SL=1000 and TP=1000 in ticks, Limitlong=-10 and Limitshort=10 in ticks, EnableTimeFilter=true, StartTime=170000, EndTime=211500, FlattenAtWindowEnd=true, Quantity=1 and Direction=TradeDir.Both. The July 16 correction table assigns zero bid offsets to Strategy 42_A. The B source uses MACD periods of 12, 26 and 9.
- **Needs:** NinjaTrader’s built-in MACD uses the primary Close series. Calculate=Calculate.OnEachTick and GetCurrentBid(0) make the live signal sensitive to intrabar ticks and bids. The class adds no secondary data series or custom indicator.
- **Limits:** The four active cross-tracking fields start at 1 and hold rounded integers after their first matching cross. Current bid and MACD retain fractional precision. The second long test compares the current values with the up-cross values stored on that same update. The intended-instrument check prints a warning on a market other than ES and execution continues.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2022-02-02-strategy-42/index.md:2-4`, `content/strategy-descriptions/2022-02-02-strategy-42/index.md:130-136`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:2-4`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:22-24`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:97-99`, `data/ocr/9b0b88d70d2baac674274019c995537ff97e55db14e21e9684f98c8dce818654.txt:23-23`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:115-115`, `strategies/strategy-42.md:33-33`, `strategies/strategy-42.md:53-54`, `strategies/strategy-42.md:71-78`, `forwardtest/book.csv:64-64`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:2-3`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:47-47`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy42_B_Enhanced.cs:14-22`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy42_B_Enhanced.cs:26-32`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy42_B_Enhanced.cs:38-44`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy42_B_Enhanced.cs:53-59`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy42_B_Enhanced.cs:64-69`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy42_B_Enhanced.cs:71-81`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy42_B_Enhanced.cs:85-91`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy42_B_Enhanced.cs:94-110`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy42_B_Enhanced.cs:112-121`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy42_B_Enhanced.cs:123-142`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy42_B_Enhanced.cs:144-163`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy42_B_Enhanced.cs:196-206`.

**Files.** [`Strategy42_B_Enhanced.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy42_B_Enhanced.cs).

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 forward test), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | ES | 83 minute | 2026-07-19 to 2026-07-24 | $0 | — | $0 | 0 | `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| ES | Minute 83 | 2019-01-01 to 2026-11-13 | 180 | -$850 | -0.05 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): ES 83-minute bars; `SL=1000`, `TP=1000`, `Limitlong=-10`, `Limitshort=10`, `EnableTimeFilter=true`, `StartTime=170000`, `EndTime=211500`, `FlattenAtWindowEnd=true`, `Quantity=1`, `Direction=Both`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSmoothPeriod=9`, `CrossLookbackBars=1`, `BaseEntryStartHour=0`, `BaseEntryStartMinute=0`, `BaseEntryStartSecond=0`, `BaseEntryEndHour=22`, `BaseEntryEndMinute=0`, `BaseEntryEndSecond=0`.
- **To know before running it:** Needs tick data: Calculate.OnEachTick evaluates MACD crosses intrabar and GetCurrentBid(0) uses the prevailing bid in live trading. The reference prints an intended-instrument warning on instruments other than ES.
- **Comparison with the author's class:** 176 identical trades on NQ, 83-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.

**Each-tick variant.** [`Strategy42_B_EnhancedOptimizedEachTick.cs`](../optimized-originals/Strategy42_B_EnhancedOptimizedEachTick.cs): the author's calculation mode, one contract, studied on the exported tick history (NQ 2025-12-08 to 2026-11-25, ES to 2026-11-13; market and stop orders fill at the next quote plus one adverse tick, $2.50 a side). About twelve months of one market regime: the evidence is weak by its length alone, whatever the figures say.

- **Settings:** chosen by the rule written before the search (the smaller of the two half-period scores, averaged over the neighbouring settings; the holding rule); 51-minute bars on NQ and MNQ, 51 on ES and MES; `MaxEntriesPerBar` 0.
- **NQ:** 114 trades, $29 a day, Sharpe 0.37, largest drawdown $8,940; the author's settings each tick: without a limit on entries 46 trades, $12 a day, Sharpe 0.22, largest drawdown $12,440; with one entry a bar 46 trades, $12 a day, Sharpe 0.22, largest drawdown $12,440.
- **ES:** 91 trades, $23 a day, Sharpe 1.09, largest drawdown $4,852; the author's settings each tick: without a limit on entries 48 trades, $14 a day, Sharpe 0.74, largest drawdown $2,242; with one entry a bar 48 trades, $14 a day, Sharpe 0.74, largest drawdown $2,242.
- **Bar length:** score of the same settings at seven neighbouring bar lengths: 48: 1.01, 49: 0.69, 50: 1.20, **51: 0.73**, 52: 1.24, 53: 0.78, 54: 0.72 (mean 0.91, lowest 0.69; the author's settings on average 0.59). **The mean over the bar lengths is the figure to expect, not the delivered length's own score**; the choice itself was made on the bar-length averages.
- **Half-period check:** the score (mean of the Sharpe ratios on NQ and ES) is 0.73 over the whole period, 0.63 in the first half and 0.84 in the second (split 2026-06-01); the author's settings score 0.48 without a limit on entries and 0.48 with one entry a bar. The same choice made on the first half alone scored 2.43 there and −0.28 in the second half, so the choice does not carry over by itself.
- **Doubled costs:** score 0.44; NQ $23 a day, ES $12 a day.
- **Concentration:** the best five days bring NQ 315% and ES 113% of the net result.
- **Fill delay:** net result a day when the strategy's own market orders fill 0.25 s (1 s) after the signal: NQ $15 ($13); ES $23 ($22) (replayed with the class's order handling; stops, targets and the session close keep their own clock).
- **Search:** 1,446 sets a market; 70.1% of them score above zero, 29.1% in both halves.
- **Port check:** 28 of 28 of NinjaTrader's trades in the comparison run (the author's settings, NQ, evaluated at bar closes, December 2025 to November 2026) are reproduced by the simulator in entry time, side and price, 28 also in the exit time.
- **Playback check:** NQ, 2026-10-19 to 2026-10-30, at the settings of an earlier choice (not the delivered ones): 3 of the 4 trades NinjaTrader's Playback made are in the simulation with the same side and an entry within 3 seconds (4 within a minute); the simulation makes 4; 3 of them leave within 3 seconds of it; gross result −$4,460 in Playback and −$4,455 simulated (the simulated prices of this class include one adverse tick a market or stop fill). A matched entry time is not a matched price: the gross results show the difference.
- The author's class ignores order errors (`RealtimeErrorHandling.IgnoreAllErrors`) and has no handler for a refused order: when a protective order is refused the position stays open without it.
