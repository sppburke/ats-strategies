# Strategy 13: the author's open-source classes

Written 2026-11-29 21:13 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-13.md`](../../strategies/strategy-13.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 13 | NQ | Core | live | 49 | 993 | 35.2 | 0.89 | -$52,065 | -$1,063 | -$72,580 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 245). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy13`

*Version:* the author's release.

Strategy13 trades crossings of the MACD line and its smoothed average on primary-bar closes. An opposite crossover can reverse the position, and NinjaTrader’s session-close handling can flatten it.

- **Entry rule:** With Calculate=Calculate.OnBarClose, compare the Default plot of MACD(Close, 12, 26, 9) with the Avg plot of MACD(Close, 12, 26, Convert.ToInt32(Period)). CrossAbove within one bar submits an EnterLong market order. A separate CrossBelow test over the same bar submits EnterShort. The line must cross to strictly above or strictly below the average. A touch alone or another close on the same side does not trigger a fresh order.
- **Exits:** An opposite-direction managed entry reverses a held position. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the native session-close exit. The class defines no stop, profit target or other exit order.
- **Filters and limits:** BarsInProgress must equal 0, and CurrentBars[0] must be at least 1. BarsRequiredToTrade=20, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. The code has no entry-hour, weekday or direction restriction. Period=32 is the only user parameter and accepts integers from 1 through int.MaxValue.
- **Size:** Both market entries pass Convert.ToInt32(DefaultQuantity) and an empty signal name. The source does not assign a contract count or change quantity with position size or P&L.
- **Documented set-up:** The May 2021 release specified NQ, MACD lengths 12/26 and smoothing lengths 9/32. It directed readers to the latest performance chart for bars. A July 2021 study compared 36-Renko and 36-range bars for strategies 1 through 15. The March 2021–March 2022 sheet lists NQ 36-range bars in both directions. The December 2021–December 2022 sheet lists NQ 48-minute bars and ES/MES 60-minute bars with Period=32, and gives 17:00 Eastern (16:00 Central) autoclose. The linking post calls for CME US Index Futures ETH. The September 2022 master list also lists NQ at 57 minutes, ES at 4 and SI at 66, all with Period=32. A November 2022 report gives CL at 30 minutes. The April 2022–April 2023 sheet gives FDAX at 59 minutes with Period=32 and a 17:00 Eastern (16:00 Central) autoclose. The Q2 2025 incubator gives ES at 26 minutes and GC at 88 minutes, both with Period=32.
- **Needs:** Two built-in NinjaTrader MACD instances use the primary Close series. Default is the fast EMA minus the slow EMA. Avg applies the smoothing period to that difference. Strategy13 adds no series and evaluates at bar close. The master sheet specifies one-tick data for historical fills. The author describes selecting that series through High order fill resolution in the Analyzer for a single-series strategy.
- **Limits:** The 2026 forward-test list identifies the strategy number, market and stage. It does not identify the class file, bar period, intraday window or Period value for that deployment.
- **Written from** (file and lines, as they stood on 2026-11-29): `downloads/gdrive/copy-of-strategy-13-nt8__1FONF38KVPzbao7ULriuKpYOHEK49P-Ry/src/Strategies/Strategy13.cs:26-31`, `downloads/gdrive/copy-of-strategy-13-nt8__1FONF38KVPzbao7ULriuKpYOHEK49P-Ry/src/Strategies/Strategy13.cs:35-65`, `downloads/gdrive/copy-of-strategy-13-nt8__1FONF38KVPzbao7ULriuKpYOHEK49P-Ry/src/Strategies/Strategy13.cs:69-96`, `strategies/strategy-13.md:18-31`, `strategies/strategy-13.md:33-39`, `content/strategy-descriptions/2021-05-31-automated-trading-strategy-13/index.md:43-59`, `content/strategy-descriptions/2021-05-31-automated-trading-strategy-13/index.md:65-67`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:23-23`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:1-1`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:32-34`, `content/the-mudder-report/2022-12-12-the-mudder-report-20-120422-121022/index.md:136-141`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:2-2`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:90-90`, `content/the-mudder-report/2022-11-21-the-mudder-report-20-111322-111822/index.md:79-81`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:1-4`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:24-24`, `downloads/gsheet/q2-2025-incubator__16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/sheets/01-q2-2025-incubator.csv:46-47`, `content/the-mudder-report/2021-11-14-the-mudder-report-weekly-update-1172021/index.md:73-73`, `content/ats-research/2021-07-05-research-question-what-if-we-use/index.md:41-51`, `downloads/gdrive/copy-of-strategy-13-nt8__1FONF38KVPzbao7ULriuKpYOHEK49P-Ry/src/Indicators/@MACD.cs:62-68`, `downloads/gdrive/copy-of-strategy-13-nt8__1FONF38KVPzbao7ULriuKpYOHEK49P-Ry/src/Indicators/@MACD.cs:77-100`, `downloads/gdrive/copy-of-strategy-13-nt8__1FONF38KVPzbao7ULriuKpYOHEK49P-Ry/src/Indicators/@MACD.cs:104-117`, `content/strategy-descriptions/2022-09-16-automated-trading-strategy-54/index.md:143-145`, `content/strategy-descriptions/2022-10-01-automated-trading-strategy-55/index.md:53-53`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:116-116`, `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/sheets/01-sheet30.csv:2-2`, `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/sheets/01-sheet30.csv:25-25`, `content/ats-research/2021-07-21-july-update-our-automated-trading/index.md:81-83`.

**Files.** [`Strategy13.cs`](../../downloads/gdrive/copy-of-strategy-13-nt8__1FONF38KVPzbao7ULriuKpYOHEK49P-Ry/src/Strategies/Strategy13.cs), [`@MACD.cs`](../../downloads/gdrive/copy-of-strategy-13-nt8__1FONF38KVPzbao7ULriuKpYOHEK49P-Ry/src/Indicators/@MACD.cs).

**The author's published back-tests and sheets.**

32 rows of the author's own result sheets and posts name this class (21 optimization, 7 backtest, 4 forward test), in 8 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | FDAX | 59 minute | 2022-04-01 to 2023-04-01 | $63,050 | 1.54 | -$16,125 | 177 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:24` |
| backtest | FDAX | 59 minute | 2022-04-01 to 2023-04-01 | $63,050 | 1.54 | -$16,125 | 177 | `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 25 |
| backtest | NQ | 48 minute | 2021-12-01 to 2022-12-01 | $78,540 | 1.20 | -$54,580 | 310 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:34` |
| backtest | ES | 60 minute | 2021-12-01 to 2022-12-01 | $42,387 | 1.25 | -$22,337 | 230 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:33` |
| backtest | MES | 60 minute | 2021-12-01 to 2022-12-01 | $4,551 | 1.31 | -$2,238 | 193 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:32` |
| backtest | NQ | 36 range | 2021-03-01 to 2022-03-01 | $130,215 | 1.06 | -$32,110 | 10,599 | `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:23` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 27).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Range 36 | 2026-08-13 to 2026-11-13 | 9,427 | -$126,915 | -4.13 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 48-minute bars; `Period=32`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `FastPeriod=12`, `SlowPeriod=26`, `LineSmoothPeriod=9`, `CrossLookback=1`.
- **Comparison with the author's class:** 2,763 identical trades on NQ, 48-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.
