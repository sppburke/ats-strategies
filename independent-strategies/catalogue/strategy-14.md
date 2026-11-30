# Strategy 14: the author's open-source classes

Written 2026-11-30 17:00 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-14.md`](../../strategies/strategy-14.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 14 B | ES | Qualified | armed | 113 | 73 | 53.4 | 1.78 | $36,588 | $324 | -$8,725 |
| Strategy 14 A | GC | Qualified | armed | 113 | 35 | 48.6 | 1.36 | $16,270 | $144 | -$23,690 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, lines 18, 40). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy14_B_Enhanced`

*Version:* "Enhanced" build of the author's 2026 forward-test package (v4), deployment B.

The strategy trades MACD crosses confirmed by DoubleStochastics and RSS during the ES deployment’s early-morning window. An opposite MACD cross can exit even when the entry filters reject the other side.

- **Entry rule:** At each eligible primary bar close the short rule runs first. IsRising is false for both DoubleStochastics K and RSS (each is flat or lower than on the previous bar), the MACD line crosses below its average within one bar, and current DoubleStochastics is at or below DShigh. Unless Direction is Long, EnterShort submits a market order for Quantity. The long rule requires both indicators strictly rising, a MACD cross above its average within one bar, and the same inclusive DShigh ceiling. Unless Direction is Short, EnterLong submits a market order for Quantity.
- **Exits:** Inside the window the code evaluates exits after the two entries. A MACD cross below its average within one bar submits ExitLong for Quantity, and a cross above submits ExitShort for Quantity. These market exits require neither slope confirmation nor a permitted entry direction. Outside the window, FlattenAtWindowEnd=true submits a market exit for Quantity on any bar close with an open position. The method then returns. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 provide the native session exit. The source specifies no price stop or target.
- **Filters and limits:** Calculate=Calculate.OnBarClose, BarsRequiredToTrade=20 and EntriesPerDirection=1. The handler requires the primary series and CurrentBars[0] of at least 1. EnableTimeFilter=true compares the bar timestamp with StartTime=31500 inclusive and EndTime=63000 exclusive. A later start wraps through midnight, while equal endpoints admit no bars. Disabling the filter bypasses the window and its flattening. DShigh=90 caps both entries. Dslow=10 is declared and unused. Direction=TradeDir.Both allows either entry side.
- **Size:** Quantity=1 is the contract count used for entries and passed to explicit exits. The strategy does not calculate size from equity or volatility.
- **Documented set-up:** The July 2026 Q3/Q4 roster lists both directions for its ES Strategy 14 row. The deployment page identifies ES as Strategy 14 B, and the Enhanced B source confirms 62-minute bars with a 03:15 inclusive to 06:30 exclusive US Central window. The release post says to retain the preset trading window and gives a one-contract default. The code sets EnableTimeFilter=true, StartTime=31500, EndTime=63000, FlattenAtWindowEnd=true, Quantity=1, Direction=TradeDir.Both, DShigh=90 and Dslow=10. DoubleStochastics(Close, 10), RSS(Close, 10, 40, 5) and MACD(Close, 12, 26, 9) use the primary close.
- **Needs:** Uses the NinjaTrader DoubleStochastics, RSS and MACD indicator types. The source header describes DoubleStochastics and RSS as vendor dependencies. The strategy adds no secondary series and its bar-close logic requires no intrabar tick stream.
- **Limits:** The 2021 post describes DoubleStochastics below 90 for longs and above 10 for shorts, with falling indicators on shorts. The Enhanced B code checks DoubleStochastics at or below DShigh on both sides and accepts flat indicators for shorts. The time gate reads platform time without conversion. Applying the class to a root other than ES prints a warning and continues.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-14.md:19-25`, `strategies/strategy-14.md:40-42`, `strategies/strategy-14.md:50-51`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:2-4`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:105`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:115`, `content/strategy-descriptions/2021-06-04-automated-trading-strategy-14/index.md:47-69`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-3`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:12-13`, `forwardtest/strategy/strategy-14-b.md:12-22`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy14_B_Enhanced.cs:10-32`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy14_B_Enhanced.cs:36-75`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy14_B_Enhanced.cs:79-105`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy14_B_Enhanced.cs:107-138`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy14_B_Enhanced.cs:141-173`.

**Files.** [`Strategy14_B_Enhanced.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy14_B_Enhanced.cs).

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 forward test), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | ES | 62 minute | 2026-07-19 to 2026-07-24 | $0 | — | $0 | 0 | `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| ES | Minute 62 | 2019-01-01 to 2026-11-13 | 398 | $6,598 | 0.17 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): ES 62-minute bars; `DShigh=90`, `Dslow=10`, `EnableTimeFilter=true`, `StartTime=31500`, `EndTime=63000`, `FlattenAtWindowEnd=true`, `Quantity=1`, `Direction=Both`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `DoubleStochasticsPeriod=10`, `RssEma1Period=10`, `RssEma2Period=40`, `RssLength=5`, `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSmoothPeriod=9`, `MacdCrossLookback=1`.
- **To know before running it:** Use US Central platform time. Applying the strategy to any root other than ES prints an advisory during DataLoaded and continues. The source header identifies DoubleStochastics and RSS as vendor indicators. The strategy calls these installed types directly.
- **Comparison with the author's class:** 401 identical trades on NQ, 62-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.

### `Strategy14`

*Version:* the author's release.

Strategy14 enters on a MACD crossover when Double Stochastics and RSS confirm the direction and Double Stochastics meets a shared ceiling. An opposite crossover or the native session-close rule can exit the position.

- **Entry rule:** On each primary bar close, compare MACD(Close, 12, 26, 9).Default with its Avg over the last bar. A cross below submits a short market entry when IsRising returns false for both DoubleStochastics(Close, 10).K and RSS(Close, 10, 40, 5), so either reading can be flat. A cross above submits a long market entry when both readings rise. IsRising compares the just-closed bar with the preceding bar. Both checks use DoubleStochastics1[0] <= DShigh. The strategy evaluates the short entry before the long entry.
- **Exits:** After both entry checks, a MACD cross below Avg in the last bar calls ExitLong and a cross above calls ExitShort, regardless of the two confirming indicators. Both are market exits. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable NinjaTrader's session-close exit. The source defines no stop or profit target.
- **Filters and limits:** Calculate=Calculate.OnBarClose and BarsRequiredToTrade=20. The update returns for BarsInProgress != 0 or CurrentBars[0] < 1. EntryHandling=EntryHandling.AllEntries and EntriesPerDirection=1. DShigh=90 and Dslow=10 each accept integers of at least 1. Only DShigh is read in the trading logic. The class has no intraday time filter.
- **Size:** Every entry and signal exit requests Convert.ToInt32(DefaultQuantity). The position size comes from the platform quantity setting.
- **Documented set-up:** The 2021 release names NQ. The March 2021–March 2022 sheet lists the NQ run as “36 range, both legs” and gives a table-wide autoclose at 17:00 Eastern (16:00 Central). The master list records ES 09-22 at period 42 and NQ 09-22 at period 80 with DShigh=90 and Dslow=10. The April 2022–April 2023 backtest lists FDAX at 52 minutes with a single parameter value of 32. The sheet does not identify that setting. The Q2 2025 incubator lists ES 03-25 at 62 minutes and GC 04-25 at 50 minutes with DShigh=90 and Dslow=10. The Q2 2025 Week 7 portfolio sheet specifies ES 06-25 at 62 minutes and GC 04-25 at 88 minutes with the same two values and no daily window stated. The separate July 2026 deployments use 88-minute GC at 17:00–20:00 Central and 62-minute ES at 03:15–06:30 Central.
- **Needs:** The strategy calls NinjaTrader's DoubleStochastics, RSS and MACD on Close. The download includes the NinjaTrader indicator sources. The code runs on the chart's primary series and adds no secondary series or tick-data dependency.
- **Limits:** The release post describes a strict long threshold below 90 and a strict short threshold above 10 with both short-side indicators falling. The source uses <= DShigh on both sides and accepts a flat reading for either short confirmation. The 2022 sheet mentions a secondary tick series in its table header. The published strategy source adds none.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2021-06-04-automated-trading-strategy-14/index.md:2-5`, `content/strategy-descriptions/2021-06-04-automated-trading-strategy-14/index.md:43-73`, `content/strategy-descriptions/2021-06-04-automated-trading-strategy-14/index.md:79-81`, `strategies/strategy-14.md:28-40`, `strategies/strategy-14.md:50-51`, `downloads/gdrive/copy-of-strategy-14-nt8__1x9Le-cLB5UBpreinK_CaKcXyytcMPPQ8/src/Strategies/Strategy14.cs:25-69`, `downloads/gdrive/copy-of-strategy-14-nt8__1x9Le-cLB5UBpreinK_CaKcXyytcMPPQ8/src/Strategies/Strategy14.cs:72-123`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:24`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:52`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:131`, `downloads/gsheet/q2-2025-forward-test-portfolio-week-7__1JXmM2fVTVyFpQkVSqwGf4qK6xoqF5KoKbXwOurQV7D4/sheets/01-q2-2025-forward-test.csv:1-2`, `downloads/gsheet/q2-2025-forward-test-portfolio-week-7__1JXmM2fVTVyFpQkVSqwGf4qK6xoqF5KoKbXwOurQV7D4/sheets/01-q2-2025-forward-test.csv:12-13`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-3`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:12-13`, `forwardtest/strategy/strategy-14-a.md:20-22`, `forwardtest/strategy/strategy-14-b.md:20-22`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:2-4`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:25-25`, `downloads/gsheet/q2-2025-incubator__16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/sheets/01-q2-2025-incubator.csv:1-3`, `downloads/gsheet/q2-2025-incubator__16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/sheets/01-q2-2025-incubator.csv:45-45`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy14_A_Enhanced.cs:18-20`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy14_B_Enhanced.cs:19-21`.

**Files.** [`Strategy14.cs`](../../downloads/gdrive/copy-of-strategy-14-nt8__1x9Le-cLB5UBpreinK_CaKcXyytcMPPQ8/src/Strategies/Strategy14.cs), [`@DoubleStochastics.cs`](../../downloads/gdrive/copy-of-strategy-14-nt8__1x9Le-cLB5UBpreinK_CaKcXyytcMPPQ8/src/Indicators/@DoubleStochastics.cs), [`@EMA.cs`](../../downloads/gdrive/copy-of-strategy-14-nt8__1x9Le-cLB5UBpreinK_CaKcXyytcMPPQ8/src/Indicators/@EMA.cs), [`@MACD.cs`](../../downloads/gdrive/copy-of-strategy-14-nt8__1x9Le-cLB5UBpreinK_CaKcXyytcMPPQ8/src/Indicators/@MACD.cs), [`@MAX.cs`](../../downloads/gdrive/copy-of-strategy-14-nt8__1x9Le-cLB5UBpreinK_CaKcXyytcMPPQ8/src/Indicators/@MAX.cs), [`@MIN.cs`](../../downloads/gdrive/copy-of-strategy-14-nt8__1x9Le-cLB5UBpreinK_CaKcXyytcMPPQ8/src/Indicators/@MIN.cs), [`@RSI.cs`](../../downloads/gdrive/copy-of-strategy-14-nt8__1x9Le-cLB5UBpreinK_CaKcXyytcMPPQ8/src/Indicators/@RSI.cs), [`@RSS.cs`](../../downloads/gdrive/copy-of-strategy-14-nt8__1x9Le-cLB5UBpreinK_CaKcXyytcMPPQ8/src/Indicators/@RSS.cs), [`@SMA.cs`](../../downloads/gdrive/copy-of-strategy-14-nt8__1x9Le-cLB5UBpreinK_CaKcXyytcMPPQ8/src/Indicators/@SMA.cs).

**The author's published back-tests and sheets.**

51 rows of the author's own result sheets and posts name this class (26 forward test, 21 optimization, 4 backtest), in 9 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | FDAX | 52 minute | 2022-04-01 to 2023-04-01 | $52,425 | 1.38 | -$16,775 | 193 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:25`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 26 |
| backtest | NQ | 36 range | 2021-03-01 to 2022-03-01 | $100,700 | 1.06 | -$27,065 | 10,606 | `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:24` |
| optimization | NQ | 80 Minute | 2021-09-01 to 2022-09-02 | $80,925 | 1.36 | -$30,460 | 220 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 131 |
| optimization | ES | 42 Minute | 2021-09-01 to 2022-09-02 | $57,062 | 1.25 | -$20,962 | 410 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 52 |
| optimization | FDAX | 86 Minute | 2021-09-01 to 2022-09-02 | $47,450 | 1.74 | -$8,975 | 97 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 236 |
| optimization | YM | 12 Minute | 2021-09-01 to 2022-09-02 | $42,560 | 1.15 | -$14,275 | 1,417 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 9 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 30).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Range 36 | 2026-08-13 to 2026-11-13 | 9,062 | -$54,090 | -1.91 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): ES 62-minute bars; `DShigh=90`, `Dslow=10`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `DoubleStochasticsPeriod=10`, `RssEma1Period=10`, `RssEma2Period=40`, `RssLength=5`, `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSmoothPeriod=9`, `MacdCrossLookback=1`.
- **Comparison with the author's class:** 2,119 identical trades on NQ, 62-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.

### `Strategy14_A_Enhanced`

*Version:* "Enhanced" build of the author's 2026 forward-test package (v4), deployment A.

Strategy 14 A buys an upward MACD crossover when Double Stochastics K and RSS both rise, and sells short on a downward crossover when neither rises. Both entries require the current stochastic value at or below the DShigh ceiling (default 90), and the GC deployment submits a market exit at the first outside-window bar close if it holds a position.

- **Entry rule:** Calculate=Calculate.OnBarClose. Inside the allowed window, the long rule requires both Double Stochastics K and RSS to rise from the previous bar, a one-bar cross of MACD.Default above MACD.Avg, DoubleStochastics1[0] <= DShigh, and Direction other than Short. The short rule requires both IsRising tests to return false, a one-bar cross below, the same inclusive DShigh ceiling, and Direction other than Long. A passing rule submits EnterLong or EnterShort as a market order for Quantity with an empty signal name. Neither rule requires a flat position.
- **Exits:** After the entry tests, a one-bar MACD cross below its average calls ExitLong for Quantity and a cross above calls ExitShort for Quantity, independently of the slope, stochastic ceiling and direction filters. Outside the window the strategy skips those cross exits. With FlattenAtWindowEnd=true it requests a market exit for Quantity according to the held side whenever an outside-window bar closes with a position. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 also enable the native session-close exit. The class sets no stop-loss or profit-target price.
- **Filters and limits:** EnableTimeFilter=true compares the primary bar’s timestamp, Time[0], in the platform’s configured time zone against StartTime=170000 inclusive and EndTime=200000 exclusive. A start later than the end wraps across midnight. Disabling the filter admits every time. Processing requires BarsInProgress equal to zero and CurrentBars[0] at least one. BarsRequiredToTrade=20, Direction=TradeDir.Both, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. Both sides use DShigh=90. Dslow=10 is declared and assigned but never read by the order rules.
- **Size:** Quantity=1 supplies the entry quantity and the quantity for every explicit market exit. The source defines no variable sizing rule.
- **Documented set-up:** The June 2021 description uses NQ with Double Stochastics period 10, RSS EMA periods 10 and 40 and length 5, and MACD fast 12, slow 26 and smoothing 9. The July 2026 Q3/Q4 roster assigns Strategy 14 A both directions on GC, 88-minute bars, 17:00–20:00 US Central. The Enhanced source uses the same indicator periods and defaults to end-of-window flattening and one contract. OrderFillResolution=OrderFillResolution.Standard and Slippage=0 are its source defaults.
- **Needs:** The class calls DoubleStochastics, RSS and MACD on Close. The source header identifies DoubleStochastics and RSS as vendor indicators. It adds no data series and uses no tick-specific inputs.
- **Limits:** The 2021 post describes a strict upper threshold for long entries and a lower threshold for shorts. The Enhanced implementation applies the inclusive upper threshold to both sides and admits flat readings on the short-side slope tests. Its GC check only prints a warning when another primary instrument is selected. An outside-window exit is evaluated at a bar close, which can occur after EndTime.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2021-06-04-automated-trading-strategy-14/index.md:2-4`, `content/strategy-descriptions/2021-06-04-automated-trading-strategy-14/index.md:43-73`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:2-4`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:97-105`, `strategies/strategy-14.md:40-50`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-3`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:12-12`, `forwardtest/strategy/strategy-14-a.md:6-14`, `forwardtest/strategy/strategy-14-a.md:20-22`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy14_A_Enhanced.cs:10-21`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy14_A_Enhanced.cs:23-39`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy14_A_Enhanced.cs:40-67`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy14_A_Enhanced.cs:68-85`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy14_A_Enhanced.cs:87-105`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy14_A_Enhanced.cs:106-137`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy14_A_Enhanced.cs:140-173`.

**Files.** [`Strategy14_A_Enhanced.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy14_A_Enhanced.cs).

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 forward test), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | GC | 88 minute | 2026-07-19 to 2026-07-24 | $0 | — | $0 | 0 | `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| GC | Minute 88 | 2019-01-01 to 2026-11-13 | 130 | -$20,990 | -0.74 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): GC 88-minute bars; `DShigh=90`, `Dslow=10`, `EnableTimeFilter=true`, `StartTime=170000`, `EndTime=200000`, `FlattenAtWindowEnd=true`, `Quantity=1`, `Direction=Both`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `DoubleStochasticsPeriod=10`, `RssFastPeriod=10`, `RssSlowPeriod=40`, `RssLength=5`, `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSmooth=9`, `EntryCrossLookback=1`, `ExitCrossLookback=1`.
- **To know before running it:** The author's recipe is for GC; the study carries it to NQ and ES as the reference there (same bars; distances that depend on the price level are converted). The class prints an intended-market warning on NQ, ES, MNQ and MES and continues processing.
- **Comparison with the author's class:** 120 identical trades on NQ, 88-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.
