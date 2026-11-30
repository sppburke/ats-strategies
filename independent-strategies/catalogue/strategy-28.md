# Strategy 28: the author's open-source classes

Written 2026-11-30 14:38 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-28.md`](../../strategies/strategy-28.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 28 | NQ | Observe | live | 4 | 2 | 50 | 1.23 | $655 | $164 | -$2,870 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 98). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy28`

*Version:* the author's release.

At a primary bar close, Strategy 28 submits entries on a crossover of two volume-weighted moving averages of 15-minute closes. A crossover of the same periods on primary closes can exit the position, and session-close handling is enabled.

- **Entry rule:** Calculate=Calculate.OnBarClose. Only a primary bar update reaches the entry logic. CrossBelow of the 36-bar VWMA against the 72-bar VWMA on Closes[1], with a one-bar lookback, submits a short market entry. The next independent test submits a long market entry when the fast VWMA crosses above the slow VWMA on the same series and lookback. Each entry passes an empty signal name. The class checks neither position direction nor whether the strategy is flat before calling the two entry methods.
- **Exits:** After both entry tests, a one-bar CrossBelow of the 36-bar VWMA against the 72-bar VWMA on primary Close submits ExitLong at market. A separate one-bar CrossAbove submits ExitShort at market. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the platform session exit. The strategy submits no price stop or profit target.
- **Filters and limits:** The method returns if BarsInProgress differs from zero or if either CurrentBars[0] or CurrentBars[1] is below one. BarsRequiredToTrade=20, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. The entry logic has no hour or weekday condition.
- **Size:** Both entry calls and both explicit exit calls pass Convert.ToInt32(DefaultQuantity). The class has no independent quantity input or position-size adjustment.
- **Documented set-up:** The August 2021 release used NQ 60-minute primary bars, 15-minute NQ entries and a 5 p.m. Eastern session close (4 p.m. Central). The NQ sheet ending March 1, 2022 described 60 minutes for both legs. The backtest ending December 1, 2022 listed NQ 45 minutes and ES 43 minutes. The April 1, 2023 workbook listed NQ and ES at 41 minutes and specified the same 5 p.m. Eastern session close. The December 2022 and April 2023 sheets list 45/180/40, matching the source defaults VMA1period=45, VMA2period=180 and SL=40. The August 2, 2023 report specified RTY 52 minutes with two contracts. The September 2023 sheet lists NKD 40 minutes and 45/180/40. The November 2026 NQ deployment listing gives no primary bar size or trading window.
- **Needs:** Four built-in VWMA instances use primary Close and the Last prices of the added NQ 06-23 15-minute series. The two primary VWMA plots are added to the chart. The strategy evaluates the four crossover rules only on primary bar closes. NinjaTrader handles the session exit separately. The archived class uses no tick series or custom indicator.
- **Limits:** The three published properties are assigned and declared, but the order logic never reads them. Both VWMA pairs use hard-coded periods of 36 and 72, and SL does not place a stop. The April 2023 sheet describes an additional one-tick series in its table header. The archived class adds only the 15-minute series and declares OrderFillResolution=OrderFillResolution.High, OrderFillResolutionType=BarsPeriodType.Minute and OrderFillResolutionValue=1.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-28.md:18-31`, `strategies/strategy-28.md:33-39`, `content/strategy-descriptions/2021-08-10-automated-trading-strategy-28/index.md:45-75`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:1-2`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:52-55`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:1-4`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:33-37`, `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/sheets/01-sheet30.csv:2-4`, `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/sheets/01-sheet30.csv:35-36`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:32-32`, `content/the-mudder-report/2023-08-02-the-mudder-report-30-7923-72823-week/index.md:155-160`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:1-3`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:56-56`, `downloads/gdrive/copy-of-strategy-28-nt8__1z7cxxWrh0Sja1RWioSU2QQC-v7aVf9rQ/src/Strategies/Strategy28.cs:26-35`, `downloads/gdrive/copy-of-strategy-28-nt8__1z7cxxWrh0Sja1RWioSU2QQC-v7aVf9rQ/src/Strategies/Strategy28.cs:38-68`, `downloads/gdrive/copy-of-strategy-28-nt8__1z7cxxWrh0Sja1RWioSU2QQC-v7aVf9rQ/src/Strategies/Strategy28.cs:70-80`, `downloads/gdrive/copy-of-strategy-28-nt8__1z7cxxWrh0Sja1RWioSU2QQC-v7aVf9rQ/src/Strategies/Strategy28.cs:83-116`, `downloads/gdrive/copy-of-strategy-28-nt8__1z7cxxWrh0Sja1RWioSU2QQC-v7aVf9rQ/src/Strategies/Strategy28.cs:118-139`, `downloads/gdrive/copy-of-strategy-28-nt8__1z7cxxWrh0Sja1RWioSU2QQC-v7aVf9rQ/src/Indicators/@VWMA.cs:28-53`.

**Files.** [`Strategy28.cs`](../../downloads/gdrive/copy-of-strategy-28-nt8__1z7cxxWrh0Sja1RWioSU2QQC-v7aVf9rQ/src/Strategies/Strategy28.cs), [`@VWMA.cs`](../../downloads/gdrive/copy-of-strategy-28-nt8__1z7cxxWrh0Sja1RWioSU2QQC-v7aVf9rQ/src/Indicators/@VWMA.cs).

**The author's published back-tests and sheets.**

29 rows of the author's own result sheets and posts name this class (19 backtest, 10 forward test), in 13 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NKD | 40 minute | 2022-09-08 to 2023-09-08 | $8,577 | 2.03 | -$2,375 | 55 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart-public-version__1KU_Q5AUl2omeytIEuGFYO5wjzdIPg24u/ATS Mudder Report, Q3 Backtest Performance Chart_Public Version.pdf`; the same result in `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | RTY | 52 minute | 2022-07-01 to 2023-07-01 | $19,530 | 1.84 | -$7,575 | 107 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | NQ | 41 minute | 2022-04-01 to 2023-04-01 | $76,080 | 1.53 | -$22,980 | 170 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:35`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 36 |
| backtest | ES | 41 minute | 2022-04-01 to 2023-04-01 | $49,475 | 1.55 | -$15,712 | 170 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:34`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 35 |
| backtest | FDAX | 42 minute | 2022-04-01 to 2023-04-01 | $46,250 | 1.61 | -$15,800 | 106 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:33`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 34 |
| backtest | RTY | 41 minute | 2022-04-01 to 2023-04-01 | $29,765 | 1.59 | -$7,085 | 170 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:36`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 37 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 25).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 60 | 2019-01-01 to 2026-11-13 | 857 | $79,895 | 0.29 |  |

The class at its code defaults with one change: the contract month written into its code (`NQ 06-23`) replaced by the current one, as the author tells subscribers to do (the file as downloaded makes 0 trades there), on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 45-minute bars; `VMA1period=45`, `VMA2period=180`, `SL=40`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `EntryFastPeriod=36`, `EntrySlowPeriod=72`, `ExitFastPeriod=36`, `ExitSlowPeriod=72`, `EntryCrossLookback=1`, `ExitCrossLookback=1`.
- **To know before running it:** The added data series follows the market on the chart (the author's code fixes one contract). Compare trade lists on NQ 12-26 with the same trading hours and Standard fills. The reference fixes its secondary series to NQ 12-26.
- **Comparison with the author's class:** 1,126 identical trades on NQ, 45-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** search finished; the final comparison runs are queued.
