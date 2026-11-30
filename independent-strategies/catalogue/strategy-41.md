# Strategy 41: the author's open-source classes

Written 2026-11-29 21:13 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-41.md`](../../strategies/strategy-41.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 41 | ES | Observe | armed | 113 | 5 | 0 | 0 | -$1,562 | -$14 | -$1,562 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 149). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy41a`

*Version:* the author's release.

Strategy 41a buys a downward MACD crossover when the signal line is above its upper threshold and sells short an upward crossover when the signal line is below its lower threshold. It skips Friday and Sunday entries and can exit through a MACD-level cross, a tick stop or a tick target.

- **Entry rule:** On a primary bar close, compute MACD(Close, 12, 26, 9). Submit a short market entry when the current signal line MACD1.Avg[0] is strictly below MACDMinimum=-18 and the MACD line crosses above its signal line within one bar. Submit a long market entry when that signal line is strictly above MACDMaximum=12 and the MACD line crosses below it within one bar. Both entries check the current bar timestamp’s calendar weekday.
- **Exits:** At each eligible primary bar close, a one-bar cross of the MACD line below ShortMACDexit=-2 submits a short market exit. A one-bar cross above LongMACDexit=2 submits a long market exit. Neither exit has a weekday restriction. The checks execute independently in the order short entry, short exit, long entry and long exit. On data load, the strategy configures a stop-market order at SL=25 ticks and a limit target at TP=100000 ticks from each entry. It uses StopTargetHandling=StopTargetHandling.PerEntryExecution and IsExitOnSessionCloseStrategy=false.
- **Filters and limits:** Entries exclude Friday and Sunday in the original Eastern clock. On a Central platform the equivalent exclusions start at 23:00 Thursday and Saturday, respectively, and end at 23:00 Friday and Sunday, respectively. The class has no intraday entry window. Calculate=Calculate.OnBarClose, EntriesPerDirection=1, EntryHandling=EntryHandling.AllEntries and BarsRequiredToTrade=20. The explicit update guards require BarsInProgress == 0 and CurrentBars[0] >= 1.
- **Size:** All four market order calls pass Convert.ToInt32(DefaultQuantity). NinjaTrader supplies the order quantity. The strategy has no configurable position-sizing rule.
- **Documented set-up:** The January 2022 source specifies NQ 36-range bars, MACDMaximum=12, MACDMinimum=-18, SL=25, TP=100000, LongMACDexit=2 and ShortMACDexit=-2, with High fills and the session-close exit off. The author also tested 45- and 9-tick stops as variants D and E. The table for the year ending March 1, 2022 lists variation F on NQ 36-range bars with no exit on close. The 2022 Strategy 54 master sheet lists the six source defaults on 45-minute NQ, 39-minute ES, 24-minute FDAX and 90-minute YM bars. The equity-futures sheet ending December 1, 2022 lists NQ 44 minutes with a 1,000,000-tick target. The sheet ending April 1, 2023 lists 19-minute NQ, 23-minute FDAX and 13-minute YM bars with those same six settings. Both sheets specify a 17:00 Eastern autoclose, or 16:00 Central. The sheet covering July 2022 through July 2023 also lists an ES 14-minute run. The Q3 sheet, published September 26, 2023 and covering the year ending September 8, lists Strategy 41a (f) on ES 14-minute bars with a stop and target of 1,000,000 ticks each and the source thresholds MACDMaximum=12, MACDMinimum=-18, LongMACDexit=2 and ShortMACDexit=-2. That row specifies no clock window or session-close override.
- **Needs:** The download includes NinjaTrader’s standard MACD indicator, which the strategy calls on primary Close. The strategy adds no data series. High historical fill resolution uses OrderFillResolutionType=BarsPeriodType.Tick and OrderFillResolutionValue=1 and requires tick history.
- **Limits:** The source Description says Friday and Saturday. Its two entry conditions and the release post specify Friday and Sunday. The Description calls the target unlimited, while the order method submits the finite TP tick distance.
- **Written from** (file and lines, as they stood on 2026-11-29): `content/strategy-descriptions/2022-01-12-automated-trading-strategy-41-and/index.md:2-5`, `content/strategy-descriptions/2022-01-12-automated-trading-strategy-41-and/index.md:153-185`, `content/strategy-descriptions/2022-01-12-automated-trading-strategy-41-and/index.md:189-195`, `content/strategy-descriptions/2022-01-12-automated-trading-strategy-41-and/index.md:273-279`, `downloads/gdrive/copy-of-strategy-41a__1uKiRy6EW4p5JkxmU-6rvbDZ77HETw29J/src/Strategies/Strategy41a.cs:26-63`, `downloads/gdrive/copy-of-strategy-41a__1uKiRy6EW4p5JkxmU-6rvbDZ77HETw29J/src/Strategies/Strategy41a.cs:65-76`, `downloads/gdrive/copy-of-strategy-41a__1uKiRy6EW4p5JkxmU-6rvbDZ77HETw29J/src/Strategies/Strategy41a.cs:80-118`, `downloads/gdrive/copy-of-strategy-41a__1uKiRy6EW4p5JkxmU-6rvbDZ77HETw29J/src/Strategies/Strategy41a.cs:120-156`, `downloads/gdrive/copy-of-strategy-41a__1uKiRy6EW4p5JkxmU-6rvbDZ77HETw29J/src/Indicators/@MACD.cs:27-59`, `strategies/strategy-41.md:23-37`, `content/strategy-descriptions/2022-09-16-automated-trading-strategy-54/index.md:2-5`, `content/strategy-descriptions/2022-09-16-automated-trading-strategy-54/index.md:22-24`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:134-134`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:158-158`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:182-182`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:269-269`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:1-1`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:74-74`, `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/sheets/01-sheet30.csv:1-2`, `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/sheets/01-sheet30.csv:55-57`, `content/newsletter/2023-09-26-automated-trading-strategies-q3-2023/index.md:2-5`, `content/newsletter/2023-09-26-automated-trading-strategies-q3-2023/index.md:20-24`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:1-6`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:74-76`, `content/the-mudder-report/2023-11-28-the-mudder-report-40-forward-test-1ec/index.md:86-94`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:20-20`, `independent-strategies/WORKFLOW.md:68-71`, `independent-strategies/catalogue/strategy-41.md:96-98`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:57-57`, `content/newsletter/2023-07-18-automated-trading-strategies-q2-2023/index.md:113-113`.

**Files.** [`Strategy41a.cs`](../../downloads/gdrive/copy-of-strategy-41a__1uKiRy6EW4p5JkxmU-6rvbDZ77HETw29J/src/Strategies/Strategy41a.cs), [`@MACD.cs`](../../downloads/gdrive/copy-of-strategy-41a__1uKiRy6EW4p5JkxmU-6rvbDZ77HETw29J/src/Indicators/@MACD.cs). A Central-time copy is used on the test machine.

**The author's published back-tests and sheets.**

83 rows of the author's own result sheets and posts name this class (58 forward test, 21 backtest, 4 optimization), in 20 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest |  |  | 2022-09-08 to 2023-09-08 | $26,650 | 11.40 | -$2,362 | 24 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart-public-version__1KU_Q5AUl2omeytIEuGFYO5wjzdIPg24u/ATS Mudder Report, Q3 Backtest Performance Chart_Public Version.pdf` |
| backtest | ES | 14 minute | 2022-09-08 to 2023-09-08 | $26,650 | 11.40 | -$2,362 | 24 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | ES | 14 minute | 2022-07-01 to 2023-07-01 | $28,000 | 8.35 | -$2,912 | 25 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | FDAX | 23 minute | 2022-04-01 to 2023-04-01 | $58,825 | 1.59 | -$18,475 | 180 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:54` |
| backtest | FDAX | 23 minute | 2022-04-01 to 2023-04-01 | $58,825 | 1.59 | -$18,475 | 180 | `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 55 |
| backtest | NQ | 19 minute | 2022-04-01 to 2023-04-01 | $44,990 | 2.08 | -$10,215 | 351 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:55` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 38).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Range 36 | 2026-08-13 to 2026-11-13 | 514 | $380 | 0.05 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): ES 14-minute bars; `MACDMaximum=12`, `MACDMinimum=-18`, `SL=1000000`, `TP=1000000`, `LongMACDexit=2`, `ShortMACDexit=-2`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MACDFastPeriod=12`, `MACDSlowPeriod=26`, `MACDSmoothPeriod=9`, `EntryCrossLookback=1`, `ExitCrossLookback=1`.
- **To know before running it:** reference is the Central-time copy. needs tick data: High historical order fills use one-tick resolution. The original Description says Friday and Saturday. The code and release post exclude Friday and Sunday for entries.
- **State:** installed; the trade-list comparison with the author's class is queued.

### `Strategy41`

*Version:* the author's release.

Strategy 41 buys a downward MACD crossover when the signal line is above its upper threshold and sells short an upward crossover when the signal line is below its lower threshold. A tick stop, a tick target or a MACD level crossing can close a position, including on days excluded from entry.

- **Entry rule:** At a primary bar close, read MACD(Close, 12, 26, 9).Avg[0]. If it is strictly below MACDMinimum=-18 and the MACD line crosses above its average with a one-bar lookback, submit a short market entry. If the average is strictly above MACDMaximum=12 and the line crosses below its average with a one-bar lookback, submit a long market entry. Both entries require the date of the current primary bar to fall outside Friday.
- **Exits:** A cross below ShortMACDexit=-2 on the MACD line submits a short market exit. A cross above LongMACDexit=2 submits a long market exit. Both use a one-bar lookback and are checked on Friday too. Independent tests run in order of short entry, short exit, long entry and long exit. Managed orders attach a stop-market at SL=25 ticks and a limit target at TP=100000 ticks relative to the entry, with StopTargetHandling=StopTargetHandling.PerEntryExecution. IsExitOnSessionCloseStrategy=false lets positions carry across the close.
- **Filters and limits:** Calculate=Calculate.OnBarClose, BarsRequiredToTrade=20, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. The strategy returns if BarsInProgress is nonzero or CurrentBars[0] is below 1. Its only calendar filter is the Friday entry exclusion. There is no intraday window or P&L limit.
- **Size:** All four market-order calls pass Convert.ToInt32(DefaultQuantity), so entries and MACD exits use the platform quantity. The class defines no position-sizing parameter.
- **Documented set-up:** The January 2022 source describes NQ 36-range bars with MACDMaximum=12, MACDMinimum=-18, SL=25, TP=100000, LongMACDexit=2 and ShortMACDexit=-2, High one-tick fills, Slippage=0 and session-close exit disabled. The 2022 optimization workbook lists 45-minute NQ, 106-minute ES, 24-minute FDAX, 90-minute YM and 103-minute RTY bars at the same six parameter values. The August 2, 2023 report lists 30-minute NQ and 13-minute YM bars for July. The September 2023 chart lists 36-minute NQ and 40-minute MNQ bars with a target of 1,000,000 ticks and the other five parameters at their original values. The Q2 2025 incubator lists ES 22-minute and NQ 59-minute bars at the six original defaults. Neither of those rows states an intraday window.
- **Needs:** Both the strategy and NinjaTrader’s standard MACD source are included in the download. The strategy calls MACD on primary-series closes. The strategy adds no secondary signal series or custom indicator. OrderFillResolution=OrderFillResolution.High, OrderFillResolutionType=BarsPeriodType.Tick and OrderFillResolutionValue=1 request one-tick data for historical fills.
- **Limits:** The source describes TP=100000 as unlimited and submits that finite tick distance to SetProfitTarget. The Friday restriction applies to entries only.
- **Written from** (file and lines, as they stood on 2026-11-29): `content/strategy-descriptions/2022-01-12-automated-trading-strategy-41-and/index.md:2-5`, `content/strategy-descriptions/2022-01-12-automated-trading-strategy-41-and/index.md:99-109`, `content/strategy-descriptions/2022-01-12-automated-trading-strategy-41-and/index.md:121-153`, `downloads/gdrive/copy-of-strategy-41__1VU0zQgD_RFq7dUo4zJq3jN9HdHsZWYL0/src/Strategies/Strategy41.cs:25-63`, `downloads/gdrive/copy-of-strategy-41__1VU0zQgD_RFq7dUo4zJq3jN9HdHsZWYL0/src/Strategies/Strategy41.cs:68-76`, `downloads/gdrive/copy-of-strategy-41__1VU0zQgD_RFq7dUo4zJq3jN9HdHsZWYL0/src/Strategies/Strategy41.cs:80-114`, `downloads/gdrive/copy-of-strategy-41__1VU0zQgD_RFq7dUo4zJq3jN9HdHsZWYL0/src/Strategies/Strategy41.cs:118-153`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:118-118`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:159-159`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:170-170`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:270-270`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:304-304`, `content/strategy-descriptions/2022-10-01-automated-trading-strategy-55/index.md:53-53`, `content/strategy-descriptions/2022-10-01-automated-trading-strategy-55/index.md:85-85`, `content/the-mudder-report/2023-08-02-the-mudder-report-30-7923-72823-week/index.md:2-4`, `content/the-mudder-report/2023-08-02-the-mudder-report-30-7923-72823-week/index.md:168-168`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:1-2`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:74-75`, `downloads/gsheet/q2-2025-incubator__16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/sheets/01-q2-2025-incubator.csv:7-7`, `downloads/gsheet/q2-2025-incubator__16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/sheets/01-q2-2025-incubator.csv:34-34`, `content/the-mudder-report/2022-04-04-the-mudder-report-backtest-audit/index.md:105-105`, `independent-strategies/catalogue/strategy-41.md:17-31`, `independent-strategies/catalogue/strategy-41.md:47-53`, `strategies/strategy-41.md:30-34`, `downloads/gdrive/copy-of-strategy-41__1VU0zQgD_RFq7dUo4zJq3jN9HdHsZWYL0/src/Indicators/@MACD.cs:27-59`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:20-20`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy41_Enhanced.cs:21-27`.

**Files.** [`Strategy41.cs`](../../downloads/gdrive/copy-of-strategy-41__1VU0zQgD_RFq7dUo4zJq3jN9HdHsZWYL0/src/Strategies/Strategy41.cs), [`@MACD.cs`](../../downloads/gdrive/copy-of-strategy-41__1VU0zQgD_RFq7dUo4zJq3jN9HdHsZWYL0/src/Indicators/@MACD.cs). A Central-time copy is used on the test machine.

**The author's published back-tests and sheets.**

43 rows of the author's own result sheets and posts name this class (30 forward test, 8 backtest, 5 optimization), in 14 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest |  |  | 2022-09-08 to 2023-09-08 | $38,620 | 2.33 | -$6,670 | 234 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart-public-version__1KU_Q5AUl2omeytIEuGFYO5wjzdIPg24u/ATS Mudder Report, Q3 Backtest Performance Chart_Public Version.pdf` |
| backtest | NQ | 36 minute | 2022-09-08 to 2023-09-08 | $38,620 | 2.33 | -$6,670 | 234 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | MNQ | 40 minute | 2022-09-08 to 2023-09-08 | $2,958 | 2.16 | -$1,094 | 213 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | NQ | 30 minute | 2022-07-01 to 2023-07-01 | $31,235 | 1.95 | -$6,480 | 268 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | YM | 13 minute | 2022-07-01 to 2023-07-01 | $14,565 | 1.28 | -$6,520 | 470 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | NQ | 36 range | 2021-03-01 to 2022-03-01 | $25,615 | 1.42 | -$9,930 | 538 | `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:53` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 28).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Range 36 | 2026-08-13 to 2026-11-13 | 549 | $6,085 | 0.63 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): ES 22-minute bars; `MACDMaximum=12`, `MACDMinimum=-18`, `SL=25`, `TP=100000`, `LongMACDexit=2`, `ShortMACDexit=-2`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MACDFastPeriod=12`, `MACDSlowPeriod=26`, `MACDSmoothPeriod=9`, `EntryCrossLookback=1`, `ExitCrossLookback=1`.
- **To know before running it:** reference is the Central-time copy. needs tick data: High order fill resolution uses one-tick history.
- **State:** installed; the trade-list comparison with the author's class is queued.

### `Strategy41_Enhanced`

*Version:* "Enhanced" build of the author's 2026 forward-test package (v4).

Strategy 41 sells upward MACD crosses when the signal line is below its lower threshold and buys downward crosses when the signal line is above its upper threshold. The forward-test version applies a Central evening window, sets order size and direction, and can flatten a position when the window ends.

- **Entry rule:** On a primary bar close inside the time window, the first entry test submits a short market order when MACD(Close, 12, 26, 9).Avg[0] is strictly below MACDMinimum=-18 and the MACD line crosses above its average within one bar. The long test submits a market order when that average is strictly above MACDMaximum=12 and the line crosses below its average within one bar. Both entries require the primary bar timestamp to fall on a day other than Friday. A long-only selection blocks shorts and a short-only selection blocks longs.
- **Exits:** Inside the window, a one-bar cross of the MACD line below ShortMACDexit=-2 submits a market exit for a short. A one-bar cross above LongMACDexit=2 submits a market exit for a long. The four tests are independent and run in short entry, short exit, long entry, long exit order. At DataLoaded the strategy configures a non-simulated stop-market order SL=25 ticks from entry and a limit profit target TP=100000 ticks from entry. StopTargetHandling=StopTargetHandling.PerEntryExecution. With FlattenAtWindowEnd=true an outside-window close submits a market exit for an open position and returns. Outside-window closes always skip the MACD tests. IsExitOnSessionCloseStrategy=false.
- **Filters and limits:** Calculate=Calculate.OnBarClose. The update guard requires BarsInProgress equal to zero and CurrentBars[0] at least 1, and BarsRequiredToTrade=20. With EnableTimeFilter=true the time gate compares the current bar timestamp to StartTime=171500 inclusive and EndTime=183000 exclusive on the Central clock. A start later than the end wraps through midnight. Disabling the time filter bypasses its flatten branch. Direction=TradeDir.Both allows entries on both sides. Friday blocks entries while leaving exits active.
- **Size:** Quantity=1 is passed to each entry and each explicit exit. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries.
- **Documented set-up:** The July 2026 Q3/Q4 table specifies the Core Strategy 41 deployment on 22-minute ES bars, long and short, from 17:15 inclusive to 18:30 exclusive in US Central time. The live book for July 19–24 records the same bars and window. The enhanced source sets EnableTimeFilter=true, StartTime=171500, EndTime=183000, FlattenAtWindowEnd=true, Quantity=1 and Direction=TradeDir.Both. Its signal and exit defaults are MACDMaximum=12, MACDMinimum=-18, SL=25, TP=100000, LongMACDexit=2 and ShortMACDexit=-2.
- **Needs:** Uses NinjaTrader’s built-in MACD of the primary Close and its CrossAbove and CrossBelow functions. The strategy adds no data series and requires no custom indicator file. Historical order fills use tick data with OrderFillResolution=OrderFillResolution.High, OrderFillResolutionType=BarsPeriodType.Tick and OrderFillResolutionValue=1.
- **Limits:** The author uses “unlimited” to describe the finite TP=100000 tick target submitted by the source. Window-end flattening waits for an outside-window primary bar close, which can occur after 18:30. If flattening is disabled, working protective orders can still fill outside the window. Applying the class to an instrument other than ES prints a warning and continues.
- **Written from** (file and lines, as they stood on 2026-11-29): `content/strategy-descriptions/2022-01-12-automated-trading-strategy-41-and/index.md:2-5`, `strategies/strategy-41.md:23-27`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:4-4`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:38-44`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:2-5`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:23-24`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:103-105`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:115-115`, `strategies/strategy-41.md:38-38`, `strategies/strategy-41.md:57-57`, `strategies/strategy-41.md:76-82`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-5`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:20-20`, `content/strategy-descriptions/2026-07-25-wave-4-week-1-results-q3q4-forward/index.md:4-4`, `content/strategy-descriptions/2026-07-25-wave-4-week-1-results-q3q4-forward/index.md:23-23`, `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:87-87`, `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:96-96`, `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174-174`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy41_Enhanced.cs:14-29`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy41_Enhanced.cs:31-56`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy41_Enhanced.cs:57-86`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy41_Enhanced.cs:89-115`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy41_Enhanced.cs:117-146`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy41_Enhanced.cs:149-197`.

**Files.** [`Strategy41_Enhanced.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy41_Enhanced.cs).

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 forward test), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | ES | 22 minute | 2026-07-19 to 2026-07-24 | $0 | — | $0 | 0 | `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| ES | Minute 22 | 2019-01-01 to 2026-11-13 | 60 | $462 | 0.06 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): ES 22-minute bars; `MACDMaximum=12`, `MACDMinimum=-18`, `SL=25`, `TP=100000`, `LongMACDexit=2`, `ShortMACDexit=-2`, `EnableTimeFilter=true`, `StartTime=171500`, `EndTime=183000`, `FlattenAtWindowEnd=true`, `Quantity=1`, `Direction=Both`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MACDFastPeriod=12`, `MACDSlowPeriod=26`, `MACDSmoothPeriod=9`, `EntryCrossLookback=1`, `ExitCrossLookback=1`.
- **To know before running it:** needs tick data: the reference uses High historical fill resolution with a one-tick fill series. Non-ES instruments print the intended-market warning and continue processing the primary bars.
- **State:** installed; the trade-list comparison with the author's class is queued.
