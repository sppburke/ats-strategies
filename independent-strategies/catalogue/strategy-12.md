# Strategy 12: the author's open-source classes

Written 2026-11-30 15:14 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-12.md`](../../strategies/strategy-12.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 12 | NQ | Core | live | 50 | 1,531 | 36.6 | 0.86 | -$78,200 | -$1,564 | -$83,725 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 252). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy12`

*Version:* the author's release.

The strategy follows changes in a Fisher transform applied to a variable moving average of closing prices. Rising values select long entries, falling values select short entries, and equal values trigger both entry calls.

- **Entry rule:** With Calculate=Calculate.OnBarClose, compute FisherTransform(VMA(Close, 9, 9), 10) on the primary series. When the previous bar's Fisher value is greater than or equal to the current value, call EnterShort with a market order. A separate test then calls EnterLong with a market order when the previous value is less than or equal to the current value. Equality therefore issues the short call first and the long call second. Both use an empty entry signal name.
- **Exits:** An accepted opposing entry reverses the position through NinjaTrader's managed orders. The class enables the platform's session-close exit with IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30. It submits no stop, profit target or separate signal exit.
- **Filters and limits:** The code returns when BarsInProgress != 0 or CurrentBars[0] < 1. The native settings include BarsRequiredToTrade=20, EntriesPerDirection=1, EntryHandling=EntryHandling.AllEntries and StartBehavior=StartBehavior.WaitUntilFlat. There is no explicit time, weekday or position filter in the entry conditions.
- **Size:** Both entry calls pass Convert.ToInt32(DefaultQuantity). Quantity comes from the platform. The strategy source assigns no numeric DefaultQuantity.
- **Documented set-up:** The May 2021 release specifies NQ, VMA period 9, VMA volatility period 9 and Fisher period 10. The March 2021–March 2022 results list NQ 36-range bars with both directions. The September 2022 Strategy 54 master list includes NQ 59-minute and ES 70-minute charts. The December 2021–December 2022 equity futures sheet lists MNQ 45-minute bars with no parameter override. That sheet and the range-bar sheet specify a 5 p.m. Eastern autoclose (4 p.m. Central) and a one-tick secondary series for the published backtests. The December 2022 post specifies CME US Index Futures ETH trading hours. The April 2022–April 2023 sheet lists FDAX 45-minute bars. The Q2 2025 Incubator sheet and the May 17–June 7, 2026 Wave 3 guide both list NQ 32-minute bars.
- **Needs:** The strategy calls NinjaTrader's VMA and FisherTransform. VMA uses CMO for volatility. CMO uses SUM on upward and downward changes, and FisherTransform uses MAX and MIN over the VMA. The class uses a single primary series and performs no intrabar tick processing.
- **Limits:** The release text describes strict comparisons and assigns long to a falling Fisher value and short to a rising value. The C# source assigns the opposite directions and includes equality on both branches. The source establishes the order of the two calls on a tie and leaves fills to NinjaTrader. The published backtest sheets describe a secondary series that the distributed class does not add.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `downloads/gdrive/copy-of-strategy-12-nt8__1cPyIPfD9ac5and-BKPPguohMmTG2xJA5/src/Strategies/Strategy12.cs:25-56`, `downloads/gdrive/copy-of-strategy-12-nt8__1cPyIPfD9ac5and-BKPPguohMmTG2xJA5/src/Strategies/Strategy12.cs:58-90`, `downloads/gdrive/copy-of-strategy-12-nt8__1cPyIPfD9ac5and-BKPPguohMmTG2xJA5/src/Indicators/@VMA.cs:46-78`, `downloads/gdrive/copy-of-strategy-12-nt8__1cPyIPfD9ac5and-BKPPguohMmTG2xJA5/src/Indicators/@CMO.cs:54-83`, `downloads/gdrive/copy-of-strategy-12-nt8__1cPyIPfD9ac5and-BKPPguohMmTG2xJA5/src/Indicators/@FisherTransform.cs:40-55`, `content/strategy-descriptions/2021-05-23-automated-trading-strategy-12/index.md:2-5`, `content/strategy-descriptions/2021-05-23-automated-trading-strategy-12/index.md:45-69`, `content/strategy-descriptions/2021-05-23-automated-trading-strategy-12/index.md:77-81`, `strategies/strategy-12.md:20-36`, `strategies/strategy-12.md:38-44`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:1-8`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:31-31`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:22-22`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:2-4`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:23-23`, `downloads/gsheet/q2-2025-incubator__16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/sheets/01-q2-2025-incubator.csv:48-48`, `downloads/gdrive/w3-experiment-guide-4__1fIE8HIzzrtz8zPZiX9ZewtI_fxcVRGpK/W3_Experiment_Guide-4.txt:9-11`, `downloads/gdrive/w3-experiment-guide-4__1fIE8HIzzrtz8zPZiX9ZewtI_fxcVRGpK/W3_Experiment_Guide-4.txt:248-248`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:25-36`, `content/the-mudder-report/2022-12-12-the-mudder-report-20-120422-121022/index.md:138-139`, `content/strategy-descriptions/2022-10-01-automated-trading-strategy-55/index.md:53-53`, `content/strategy-descriptions/2022-10-01-automated-trading-strategy-55/index.md:83-85`, `content/strategy-descriptions/2022-09-16-automated-trading-strategy-54/index.md:2-5`.

**Files.** [`Strategy12.cs`](../../downloads/gdrive/copy-of-strategy-12-nt8__1cPyIPfD9ac5and-BKPPguohMmTG2xJA5/src/Strategies/Strategy12.cs).

**The author's published back-tests and sheets.**

28 rows of the author's own result sheets and posts name this class (21 optimization, 5 backtest, 2 forward test), in 8 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | FDAX | 45 minute | 2022-04-01 to 2023-04-01 | $174,675 | 1.39 | -$41,775 | 587 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:23`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 24 |
| backtest | MNQ | 45 minute | 2021-12-01 to 2022-12-01 | $11,516 | 1.21 | -$3,176 | 646 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:31` |
| backtest | NQ | 36 range | 2021-03-01 to 2022-03-01 | $123,425 | 1.05 | $27,305 | 16,787 | `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:22` |
| optimization | NQ | 59 Minute | 2021-09-01 to 2022-09-02 | $129,995 | 1.22 | -$47,085 | 696 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 25 |
| optimization | FDAX | 77 Minute | 2021-09-01 to 2022-09-02 | $120,250 | 1.30 | -$33,500 | 406 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 55 |
| optimization | ES | 70 Minute | 2021-09-01 to 2022-09-02 | $98,050 | 1.32 | -$15,512 | 591 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 36 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 25).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Range 36 | 2026-08-13 to 2026-11-13 | 14,692 | -$160,095 | -4.78 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): MNQ 45-minute bars; no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `VmaPeriod=9`, `VmaVolatilityPeriod=9`, `FisherPeriod=10`, `FisherLookbackBars=1`.
- **To know before running it:** Documented on MNQ. The published backtest specifies one-tick secondary data. The distributed strategy uses only the primary series.
- **Comparison with the author's class:** 6,304 identical trades on NQ, 45-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.
