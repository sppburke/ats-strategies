# Strategy 29: the author's open-source classes

Written 2026-11-30 15:14 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-29.md`](../../strategies/strategy-29.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 29 | NQ | Observe | live | 5 | 6 | 50 | 1.29 | $4,700 | $940 | -$16,210 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 66). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy29`

*Version:* the author's release.

Strategy 29 buys upward crosses and sells downward crosses between two pairs of volume-weighted moving averages. The averages all use 15-minute NQ closes, while the primary chart sets the instrument traded and the timing of the four order checks.

- **Entry rule:** On a primary bar close, test four independent conditions in source order with a one-bar lookback. Enter short when the 36-period VWMA crosses below the 72, enter long when the 36 crosses above the 72, enter short when the 18 crosses below the 36, and enter long when the 18 crosses above the 36. Each qualifying condition calls EnterShort or EnterLong with the integer DefaultQuantity and an empty signal name. An average remaining above or below the other does not by itself trigger an order.
- **Exits:** An opposite market entry can reverse the existing position. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the native session-close exit by default. The order logic has no separate exit signal, stop or profit target.
- **Filters and limits:** Calculate=Calculate.OnBarClose. The code processes BarsInProgress 0 only and requires the current bar index to be at least 1 on both series. It sets BarsRequiredToTrade=20, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. There is no clock or weekday entry filter.
- **Size:** Every market entry passes Convert.ToInt32(DefaultQuantity). The class does not assign DefaultQuantity or vary order size with performance. The August 2, 2023 update lists two contracts for its HG setup.
- **Documented set-up:** The August 2021 release used NQ on 30-minute bars and instructed readers to disable the 17:00 Eastern (16:00 Central) close. The table through March 1, 2022 listed NQ at 30 minutes for “both legs” with no exit on close. The table through December 1, 2022 listed NQ 50-minute and ES 43-minute, with 45/180/40 and a 17:00 Eastern autoclose in the header. The April 9, 2023 report linked the table through April 1, which listed both NQ and ES at 52 minutes with VMA1period=45, VMA2period=180 and SL=40. Its spreadsheet header specified autoclose at 17:00 Eastern (16:00 Central) and gave no entry window. On August 2, 2023 the author proposed adding HG at 50 minutes. The November 2026 NQ deployment page gives no bars or parameters.
- **Needs:** The executable source adds an NQ 06-23 Last series at 15-minute resolution. The download includes NinjaTrader’s VWMA indicator source. Three instances read Closes[1] with periods 36, 72 and 18. All four market entries use the primary series. The class has no tick callback or custom indicator dependency.
- **Limits:** VMA1period, VMA2period and SL appear on the settings panel but do not feed the compiled order logic. The release describes the 18/36 tests as using the default series, whereas the shipped code uses the same NQ secondary for all three VWMAs. Its SetDefaults enables session-close exits despite the original 30-minute description. The April sheet mentions a secondary one-tick feed in its general header. This class explicitly adds only the 15-minute NQ series.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-29.md:20-31`, `content/strategy-descriptions/2021-08-10-automated-trading-strategy-29/index.md:2-5`, `content/strategy-descriptions/2021-08-10-automated-trading-strategy-29/index.md:45-75`, `content/strategy-descriptions/2021-08-10-automated-trading-strategy-29/index.md:111-115`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:1-5`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:56-59`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:1-4`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:41-44`, `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/sheets/01-sheet30.csv:1-4`, `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/sheets/01-sheet30.csv:42-43`, `forwardtest/strategy/strategy-29.md:12-22`, `downloads/gdrive/copy-of-strategy-29-nt8__166qKSHwBaGvIwhSbh2F0xV_z5Q5cE0sb/src/Strategies/Strategy29.cs:24-33`, `downloads/gdrive/copy-of-strategy-29-nt8__166qKSHwBaGvIwhSbh2F0xV_z5Q5cE0sb/src/Strategies/Strategy29.cs:35-64`, `downloads/gdrive/copy-of-strategy-29-nt8__166qKSHwBaGvIwhSbh2F0xV_z5Q5cE0sb/src/Strategies/Strategy29.cs:65-75`, `downloads/gdrive/copy-of-strategy-29-nt8__166qKSHwBaGvIwhSbh2F0xV_z5Q5cE0sb/src/Strategies/Strategy29.cs:77-110`, `downloads/gdrive/copy-of-strategy-29-nt8__166qKSHwBaGvIwhSbh2F0xV_z5Q5cE0sb/src/Strategies/Strategy29.cs:112-132`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:33-33`, `content/the-mudder-report/2023-04-09-the-mudder-report-30-40223-040723/index.md:3-3`, `content/the-mudder-report/2023-04-09-the-mudder-report-30-40223-040723/index.md:34-38`, `content/the-mudder-report/2023-01-23-the-mudder-report-30-11523-12023/index.md:50-50`, `content/the-mudder-report/2023-02-12-the-mudder-report-30-2523-021023/index.md:40-40`, `content/the-mudder-report/2023-08-02-the-mudder-report-30-7923-72823-week/index.md:155-161`, `downloads/gdrive/copy-of-strategy-29-nt8__166qKSHwBaGvIwhSbh2F0xV_z5Q5cE0sb/src/Indicators/@VWMA.cs:2-2`, `downloads/gdrive/copy-of-strategy-29-nt8__166qKSHwBaGvIwhSbh2F0xV_z5Q5cE0sb/src/Indicators/@VWMA.cs:27-36`, `downloads/gdrive/copy-of-strategy-29-nt8__166qKSHwBaGvIwhSbh2F0xV_z5Q5cE0sb/src/Indicators/@VWMA.cs:94-103`.

**Files.** [`Strategy29.cs`](../../downloads/gdrive/copy-of-strategy-29-nt8__166qKSHwBaGvIwhSbh2F0xV_z5Q5cE0sb/src/Strategies/Strategy29.cs), [`@VWMA.cs`](../../downloads/gdrive/copy-of-strategy-29-nt8__166qKSHwBaGvIwhSbh2F0xV_z5Q5cE0sb/src/Indicators/@VWMA.cs).

**The author's published back-tests and sheets.**

22 rows of the author's own result sheets and posts name this class (22 backtest), in 6 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | HG | 50 minute | 2022-07-01 to 2023-07-01 | $33,937 | 1.49 | -$6,987 | 272 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | NQ | 52 minute | 2022-04-01 to 2023-04-01 | $111,100 | 1.39 | -$30,650 | 301 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:42`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 43 |
| backtest | FDAX | 43 minute | 2022-04-01 to 2023-04-01 | $85,950 | 1.44 | -$15,075 | 257 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:39`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 40 |
| backtest | EMD | 52 minute | 2022-04-01 to 2023-04-01 | $75,960 | 1.34 | -$37,310 | 270 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:40`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 41 |
| backtest | ES | 52 minute | 2022-04-01 to 2023-04-01 | $75,875 | 1.43 | -$22,887 | 301 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:41`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 42 |
| backtest | YM | 52 minute | 2022-04-01 to 2023-04-01 | $44,795 | 1.36 | -$16,510 | 301 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:44`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 45 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 21).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 30 | 2019-01-01 to 2026-11-13 | 3,565 | $26,805 | 0.05 |  |

The class at its code defaults with one change: the contract month written into its code (`NQ 06-23`) replaced by the current one, as the author tells subscribers to do (the file as downloaded makes 0 trades there), on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 50-minute bars; `VMA1period=45`, `VMA2period=180`, `SL=40`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `FastVwmaPeriod=18`, `MiddleVwmaPeriod=36`, `SlowVwmaPeriod=72`, `CrossLookbackBars=1`.
- **To know before running it:** The added data series follows the market on the chart (the author's code fixes one contract). For a like-for-like trade-list comparison, use NQ 12-26 as primary with the same history and trading-hours settings on both sides. The replica always uses NQ 12-26 as its 15-minute input. Use Standard fill for both classes. Their native source default requests High. The ranked sheet header mentions an added one-tick series. The archived class adds only 15-minute NQ bars.
- **Comparison with the author's class:** 2,419 identical trades on NQ, 50-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (Standard fills too, slippage 0, modeled costs, the reference set-up of the study).
- **State:** search finished; the final comparison runs are queued.
