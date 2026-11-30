# Strategy 24: the author's open-source classes

Written 2026-11-30 10:17 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-24.md`](../../strategies/strategy-24.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 24 | NQ | Observe | live | 5 | 5 | 20 | 0.04 | -$22,855 | -$4,571 | -$22,855 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 220). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy24`

*Version:* the author's release.

Strategy 24 trades volume-weighted moving average crossovers. It evaluates long signals on 5-minute NQ closes and short signals on 15-minute NQ closes when the primary bar closes.

- **Entry rule:** Calculate=Calculate.OnBarClose. On a primary-series update, CrossBelow(VWMA1, VWMA2, 1) submits EnterShort at market. VWMA1 uses 40 closes and VWMA2 uses 90 closes from Closes[2], the 15-minute series. A separate, subsequent CrossAbove(VWMA3, VWMA4, 1) submits EnterLong at market. VWMA3 uses 45 closes and VWMA4 uses 90 closes from Closes[1], the 5-minute series. Each test requires a directional cross within a one-bar lookback. Both tests can execute on the same primary update.
- **Exits:** An opposite managed entry can reverse an open position. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable native session-close handling by default. The strategy has no explicit exit order, price stop, trailing stop or profit target.
- **Filters and limits:** BarsInProgress != 0 returns immediately. The strategy also returns if any of CurrentBars[0], CurrentBars[1] or CurrentBars[2] is below 1. BarsRequiredToTrade=20, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. There is no coded intraday window or weekday filter.
- **Size:** Both market entries use Convert.ToInt32(DefaultQuantity) and an empty signal name. The class has no custom quantity input and does not assign DefaultQuantity.
- **Documented set-up:** The July 2021 release gives a 5-minute NQ primary and recommends holding through the 17:00 Eastern (16:00 Central) close. The post also gives 30 minutes for crypto and recommends continuous trading from Tuesday through Friday. The March 2022 sheet specifies 5 minutes for both legs and no exit on close. The released class fixes its two added series at 5 and 15 minutes. The December 2022 sheet gives NQ and ES 44 minutes with 45/180 and autoclose at 17:00 Eastern (16:00 Central). The author recommended the CME US Index Futures ETH session template for reproducing those tests. The April 2022–April 2023 ranked row gives NQ 44 minutes with 45/180, and its worksheet specifies autoclose at 17:00 Eastern (16:00 Central). The August 2, 2023 portfolio update lists NQ, ES and RTY at 36 minutes and HG at 60 minutes. The published 45/180 values correspond to VMA1period=45 and VMA2period=180 in the class defaults.
- **Needs:** The download includes the built-in VWMA. Its four instances weight 5- and 15-minute NQ Last closing prices by bar volume. The archived source adds 5-minute NQ 06-23 first and 15-minute NQ 06-23 second. It adds no tick series and calls no custom indicator.
- **Limits:** VMA1period and VMA2period are declared and assigned but the four VWMA calls use fixed lengths. The release asks users to hold through the close and the source description says the same. The executable default enables the native close exit. The later 44-minute worksheet specifies autoclose and describes a secondary one-tick series. The released code registers only the 5- and 15-minute series. The source also initializes OrderFillResolution=OrderFillResolution.High, even though it adds two series.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-24.md:16-31`, `strategies/strategy-24.md:33-39`, `content/strategy-descriptions/2021-07-27-automated-trading-strategy-24/index.md:2-5`, `content/strategy-descriptions/2021-07-27-automated-trading-strategy-24/index.md:45-73`, `content/strategy-descriptions/2021-07-27-automated-trading-strategy-24/index.md:93-107`, `downloads/gdrive/copy-of-strategy-24__1WmQDY6adJnxLWi4_5-iQMxpa5jfG8JDB/src/Strategies/Strategy24.cs:13-34`, `downloads/gdrive/copy-of-strategy-24__1WmQDY6adJnxLWi4_5-iQMxpa5jfG8JDB/src/Strategies/Strategy24.cs:36-76`, `downloads/gdrive/copy-of-strategy-24__1WmQDY6adJnxLWi4_5-iQMxpa5jfG8JDB/src/Strategies/Strategy24.cs:79-118`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:2-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:29-29`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:1-1`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:43-44`, `content/the-mudder-report/2022-12-12-the-mudder-report-20-120422-121022/index.md:136-139`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:1-4`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:26-26`, `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/sheets/01-sheet30.csv:2-2`, `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/sheets/01-sheet30.csv:27-27`, `content/the-mudder-report/2023-08-02-the-mudder-report-30-7923-72823-week/index.md:155-159`, `downloads/gdrive/copy-of-strategy-24__1WmQDY6adJnxLWi4_5-iQMxpa5jfG8JDB/src/Indicators/@VWMA.cs:28-36`.

**Files.** [`Strategy24.cs`](../../downloads/gdrive/copy-of-strategy-24__1WmQDY6adJnxLWi4_5-iQMxpa5jfG8JDB/src/Strategies/Strategy24.cs), [`@VWMA.cs`](../../downloads/gdrive/copy-of-strategy-24__1WmQDY6adJnxLWi4_5-iQMxpa5jfG8JDB/src/Indicators/@VWMA.cs).

**The author's published back-tests and sheets.**

10 rows of the author's own result sheets and posts name this class (10 backtest), in 6 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 36 minute | 2022-07-01 to 2023-07-01 | $60,045 | 1.68 | -$15,960 | 110 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | ES | 36 minute | 2022-07-01 to 2023-07-01 | $32,475 | 1.64 | -$9,087 | 108 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | RTY | 36 minute | 2022-07-01 to 2023-07-01 | $16,155 | 1.51 | -$4,675 | 108 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | HG | 60 minute | 2022-07-01 to 2023-07-01 | $10,188 | 1.51 | -$4,500 | 67 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | NQ | 44 minute | 2022-04-01 to 2023-04-01 | $54,410 | 1.50 | -$14,410 | 106 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:26`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 27 |
| backtest | NQ | 44 minute | 2021-12-01 to 2022-12-01 | $83,885 | 1.79 | -$14,860 | 103 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:43` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 9).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 30 | 2019-01-01 to 2026-11-13 | 1,181 | $78,155 | 0.22 |  |

The class at its code defaults with one change: the contract month written into its code (`NQ 06-23`) replaced by the current one, as the author tells subscribers to do (the file as downloaded makes 0 trades there), on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 44-minute bars; `VMA1period=45`, `VMA2period=180`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `ShortFastPeriod=40`, `ShortSlowPeriod=90`, `LongFastPeriod=45`, `LongSlowPeriod=90`, `ShortCrossLookback=1`, `LongCrossLookback=1`.
- **To know before running it:** The added data series follows the market on the chart (the author's code fixes one contract). Use Standard fill for both classes. The source initializes OrderFillResolution.High and adds two secondary series. The published VMA1period and VMA2period inputs are unused by the compiled signal code. Use NQ 12-26 as the primary for trade-list parity so both classes read the same instrument on the 5- and 15-minute series.
- **Comparison with the author's class:** 898 identical trades on NQ, 44-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.
