# Strategy 26: the author's open-source classes

Written 2026-11-30 15:14 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-26.md`](../../strategies/strategy-26.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 26 | NQ | Observe | live | 4 | 6 | 33.3 | 0.48 | -$8,780 | -$2,195 | -$9,470 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 190). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy26`

*Version:* the author's release.

The strategy trades crossovers of 36- and 72-bar volume-weighted moving averages. It uses the primary chart for long entries and short exits, 15-minute NQ for short entries and 5-minute NQ for long exits.

- **Entry rule:** Calculate=Calculate.OnBarClose. On a primary-series update, CrossBelow on the 15-minute NQ fast and slow VWMAs over one bar submits EnterShort at market. A separate CrossAbove on the primary fast and slow VWMAs over one bar submits EnterLong at market. The averages use their respective close series and the short-entry test runs first.
- **Exits:** After both entry tests, a one-bar CrossBelow of the fast VWMA through the slow VWMA on 5-minute NQ calls ExitLong at market. The same one-bar upward cross on the primary series used for long entry also calls ExitShort at market. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30. The class submits neither a protective stop nor a profit target.
- **Filters and limits:** The source processes BarsInProgress equal to zero and returns if any of CurrentBars[0], CurrentBars[1] or CurrentBars[2] is strictly below 1. BarsRequiredToTrade=20 and EntriesPerDirection=1. The strategy has no clock or weekday entry filter.
- **Size:** Both entry orders and both exit orders pass Convert.ToInt32(DefaultQuantity). The source does not assign DefaultQuantity.
- **Documented set-up:** The August 2021 release describes NQ on 30-minute primary bars with 36/72 VWMAs and instructs readers to disable the 5 p.m. Eastern (4 p.m. Central) session-close exit. The March 2021–March 2022 sheet describes the bars as “30 min (both legs)” and disables exit on close. The December 2021–December 2022 master sheet specifies autoclose at 5 p.m. Eastern (4 p.m. Central) and lists MNQ, NQ, ES and RTY at 43 minutes and EMD at 47. The April 2022–April 2023 sheet lists YM 49, NQ 38, ES 41, EMD 47, FDAX 36 and RTY 41 minutes. The companion April spreadsheet repeats those rows and specifies the same 5 p.m. Eastern (4 p.m. Central) autoclose. The Q2 table linked in July 2023 lists ES 53, HG 38 and YM 52 with the same three parameter values. The August 2, 2023 forward-test update replaced RTY with ES at 53 minutes and retained HG. The September 2023 sheet lists MYM and YM at 49 minutes. The master, April and September sheets list the inputs 45/180/40, matching VMA1period=45, VMA2period=180 and SL=40. The November 2026 forward-test listing names NQ and gives no bar period or entry window.
- **Needs:** The download includes the built-in VWMA source. The strategy uses six VWMA instances. It adds NQ 06-23 Last data at 5 and 15 minutes in that order. The April sheet mentions a one-tick secondary series in its general test header. The archived class adds the two minute series and specifies High order fill resolution with a one-minute interval. The author’s fill instructions require Standard for a strategy with embedded secondary series.
- **Limits:** VMA1period, VMA2period and SL appear as public settings, but the executable indicator and order calls use none of them. The release text puts long entry on 15 minutes and long exit on the primary chart. The downloaded code puts long entry on the primary chart and long exit on 5 minutes. The release also describes end-of-day liquidation later in the same article despite its earlier instruction to disable it.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `downloads/gdrive/copy-of-strategy-26-nt8__1HRO82i5zy7zbGFAbDjRkTXbgZQwDO-Gs/src/Strategies/Strategy26.cs:38-66`, `downloads/gdrive/copy-of-strategy-26-nt8__1HRO82i5zy7zbGFAbDjRkTXbgZQwDO-Gs/src/Strategies/Strategy26.cs:68-81`, `downloads/gdrive/copy-of-strategy-26-nt8__1HRO82i5zy7zbGFAbDjRkTXbgZQwDO-Gs/src/Strategies/Strategy26.cs:84-118`, `downloads/gdrive/copy-of-strategy-26-nt8__1HRO82i5zy7zbGFAbDjRkTXbgZQwDO-Gs/src/Strategies/Strategy26.cs:120-138`, `content/strategy-descriptions/2021-08-06-automated-trading-strategy-26/index.md:27-31`, `content/strategy-descriptions/2021-08-06-automated-trading-strategy-26/index.md:45-73`, `content/strategy-descriptions/2021-08-06-automated-trading-strategy-26/index.md:95-97`, `strategies/strategy-26.md:20-31`, `strategies/strategy-26.md:33-39`, `forwardtest/book.csv:190-190`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:2-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:31-31`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:1-1`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:47-51`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:1-4`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:27-32`, `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/sheets/01-sheet30.csv:2-2`, `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/sheets/01-sheet30.csv:28-33`, `content/the-mudder-report/2023-08-02-the-mudder-report-30-7923-72823-week/index.md:118-125`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:1-6`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:55-56`, `downloads/gdrive/copy-of-strategy-26-nt8__1HRO82i5zy7zbGFAbDjRkTXbgZQwDO-Gs/src/Indicators/@VWMA.cs:30-53`, `content/newsletter/2023-07-18-automated-trading-strategies-q2-2023/index.md:113-113`, `content/the-mudder-report/2021-11-14-the-mudder-report-weekly-update-1172021/index.md:73-73`.

**Files.** [`Strategy26.cs`](../../downloads/gdrive/copy-of-strategy-26-nt8__1HRO82i5zy7zbGFAbDjRkTXbgZQwDO-Gs/src/Strategies/Strategy26.cs), [`@VWMA.cs`](../../downloads/gdrive/copy-of-strategy-26-nt8__1HRO82i5zy7zbGFAbDjRkTXbgZQwDO-Gs/src/Indicators/@VWMA.cs).

**The author's published back-tests and sheets.**

81 rows of the author's own result sheets and posts name this class (55 forward test, 26 backtest), in 18 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | YM | 49 minute | 2022-09-08 to 2023-09-08 | $25,050 | 1.74 | -$8,615 | 114 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart-public-version__1KU_Q5AUl2omeytIEuGFYO5wjzdIPg24u/ATS Mudder Report, Q3 Backtest Performance Chart_Public Version.pdf`; the same result in `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | MYM | 49 minute | 2022-09-08 to 2023-09-08 | $3,079 | 1.96 | -$647 | 112 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | ES | 53 minute | 2022-07-01 to 2023-07-01 | $33,563 | 1.87 | -$7,362 | 107 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | YM | 52 minute | 2022-07-01 to 2023-07-01 | $22,265 | 1.88 | -$6,520 | 52 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | HG | 38 minute | 2022-07-01 to 2023-07-01 | $17,300 | 1.52 | -$8,375 | 132 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | NQ | 38 minute | 2022-04-01 to 2023-04-01 | $79,525 | 1.48 | -$22,910 | 171 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:28`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 29 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 51).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 30 | 2019-01-01 to 2026-11-13 | 1,637 | -$38,815 | -0.11 |  |

The class at its code defaults with one change: the contract month written into its code (`NQ 06-23`) replaced by the current one, as the author tells subscribers to do (the file as downloaded makes 0 trades there), on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): YM 49-minute bars; `VMA1period=45`, `VMA2period=180`, `SL=40`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `FastVwmaPeriod=36`, `SlowVwmaPeriod=72`, `ShortEntryCrossLookback=1`, `LongExitCrossLookback=1`, `PrimaryCrossLookback=1`.
- **To know before running it:** The author's recipe is for YM; the study carries it to NQ and ES as the reference there (same bars; distances that depend on the price level are converted). Adds another instrument: NQ 12-26. All orders are on the primary instrument. The 5- and 15-minute NQ series supply signals. The published VMA1period, VMA2period and SL inputs are unused by the executable class.
- **Comparison with the author's class:** 987 identical trades on NQ, 49-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (Standard fills too, slippage 0, modeled costs, the reference set-up of the study).
- **State:** search finished; the final comparison runs are queued.
