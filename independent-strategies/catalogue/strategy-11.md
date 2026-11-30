# Strategy 11: the author's open-source classes

Written 2026-11-30 11:56 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-11.md`](../../strategies/strategy-11.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 11 | NQ | Core | live | 49 | 797 | 34.6 | 0.83 | -$72,110 | -$1,472 | -$82,755 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 250). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy11`

*Version:* the author's release.

Strategy 11 trades crossings of a shared level by a Fisher transform calculated on a variable moving average of closing prices. It can trade both directions and flatten at session close.

- **Entry rule:** With Calculate=Calculate.OnBarClose, the strategy evaluates the primary series after the bar closes. It uses VMA(Close, 9, 9) as the input to FisherTransform(VMA1, 10). CrossBelow(FisherTransform1, Variable0, 1) submits a short market entry and CrossAbove(FisherTransform1, Variable0, 1) submits a long market entry. The one-bar lookback tests a new cross on the closing bar. A close of the oscillator exactly at Variable0=0 does not itself trigger either entry. The short test runs first and the long test is a separate if statement.
- **Exits:** An opposite managed market entry reverses an existing position. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the platform session exit. The class places no protective stop or profit target.
- **Filters and limits:** Updates return when BarsInProgress != 0 or CurrentBars[0] < 1. BarsRequiredToTrade=20. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries limit same-direction entries. The sole user setting, Variable0=0, is an integer from -10 through int.MaxValue. There is no clock, weekday or direction filter in the entry code.
- **Size:** Both entries pass Convert.ToInt32(DefaultQuantity) and an empty signal name. The class has no sizing schedule or quantity override.
- **Documented set-up:** The May 2021 release names NQ, the zero threshold and periods 9, 9 and 10, and directs readers to the current performance chart for bars. In July 2021 the author compared NQ Range 36 and NQ Renko 36 for strategies 1 to 15. The March 2021 to March 2022 sheet lists NQ Range 36 in both directions. The 2022 multi-market sheet includes ES 36, NQ 45 and FDAX 112 minutes with Variable0=0. The December 2021 to December 2022 equity-futures sheet lists NQ 47 minutes. The April 2022 to April 2023 row lists FDAX 37 minutes with “na” in the parameters column. Its workbook header and the two NQ backtest headers specify autoclose at 17:00 Eastern (16:00 Central). The Q2 2025 incubator lists GC 62 minutes and 6B 86 minutes at Variable0=0. The 2026 NQ deployment listing gives neither bars nor a trading window.
- **Needs:** The strategy computes its signal from the primary Close series with NinjaTrader’s VMA and FisherTransform on bar close. It adds no secondary instrument or tick series. The published backtest headers describe a secondary one-tick series for fills. The author specifies High order fill resolution with tick data in Strategy Analyzer.
- **Limits:** The source delegates session-close timing and order quantity to NinjaTrader. The strategy number in the forward-test listing does not establish the exact source build or settings used for that deployment.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-11.md:7-13`, `strategies/strategy-11.md:18-29`, `strategies/strategy-11.md:36-44`, `content/strategy-descriptions/2021-05-20-automated-trading-strategy-11/index.md:45-69`, `downloads/gdrive/copy-of-strategy-11-nt8__1n6iYC0gzEBxr1o2k62M6XdTAw7_jeALH/src/Strategies/Strategy11.cs:25-57`, `downloads/gdrive/copy-of-strategy-11-nt8__1n6iYC0gzEBxr1o2k62M6XdTAw7_jeALH/src/Strategies/Strategy11.cs:59-96`, `content/ats-research/2021-07-05-research-question-what-if-we-use/index.md:41-53`, `data/ocr/7558ac185a2ea7c25dec0c873d3221b81f2a2bbd51209d1adecd2f6bb24298ce.txt:5-5`, `data/ocr/df91cce7cc8f69eac10f7e5634d251efbbda2ad9e42bfe36be4ac6a3a3c1d3ff.txt:4-4`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:21-21`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:70-70`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:98-98`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:246-246`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:1-1`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:30-30`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:2-4`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:22-22`, `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/sheets/01-sheet30.csv:2-2`, `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/sheets/01-sheet30.csv:23-23`, `downloads/gsheet/q2-2025-incubator__16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/sheets/01-q2-2025-incubator.csv:49-50`, `strategies/strategy-11.md:29-36`, `content/strategy-descriptions/2022-09-16-automated-trading-strategy-54/index.md:79-79`, `content/the-mudder-report/2022-08-08-the-mudder-report-20/index.md:38-38`, `content/ats-research/2021-07-21-july-update-our-automated-trading/index.md:81-83`, `content/the-mudder-report/2021-11-14-the-mudder-report-weekly-update-1172021/index.md:73-73`, `forwardtest/README.md:6-11`, `forwardtest/README.md:308-308`.

**Files.** [`Strategy11.cs`](../../downloads/gdrive/copy-of-strategy-11-nt8__1n6iYC0gzEBxr1o2k62M6XdTAw7_jeALH/src/Strategies/Strategy11.cs), [`@CMO.cs`](../../downloads/gdrive/copy-of-strategy-11-nt8__1n6iYC0gzEBxr1o2k62M6XdTAw7_jeALH/src/Indicators/@CMO.cs), [`@FisherTransform.cs`](../../downloads/gdrive/copy-of-strategy-11-nt8__1n6iYC0gzEBxr1o2k62M6XdTAw7_jeALH/src/Indicators/@FisherTransform.cs), [`@MAX.cs`](../../downloads/gdrive/copy-of-strategy-11-nt8__1n6iYC0gzEBxr1o2k62M6XdTAw7_jeALH/src/Indicators/@MAX.cs), [`@MIN.cs`](../../downloads/gdrive/copy-of-strategy-11-nt8__1n6iYC0gzEBxr1o2k62M6XdTAw7_jeALH/src/Indicators/@MIN.cs), [`@SUM.cs`](../../downloads/gdrive/copy-of-strategy-11-nt8__1n6iYC0gzEBxr1o2k62M6XdTAw7_jeALH/src/Indicators/@SUM.cs), [`@VMA.cs`](../../downloads/gdrive/copy-of-strategy-11-nt8__1n6iYC0gzEBxr1o2k62M6XdTAw7_jeALH/src/Indicators/@VMA.cs).

**The author's published back-tests and sheets.**

29 rows of the author's own result sheets and posts name this class (22 optimization, 5 backtest, 2 forward test), in 7 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | FDAX | 37 minute | 2022-04-01 to 2023-04-01 | $82,325 | 1.58 | -$11,175 | 224 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:22`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 23 |
| backtest | NQ | 47 minute | 2021-12-01 to 2022-12-01 | $99,725 | 1.41 | -$24,480 | 241 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:30` |
| backtest | NQ | 36 range | 2021-03-01 to 2022-03-01 | -$34,130 | 0.98 | -$67,055 | 7,923 | `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:21` |
| optimization | NQ | 45 Minute | 2021-09-01 to 2022-09-02 | $75,710 | 1.28 | -$27,490 | 273 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 98 |
| optimization | ES | 36 Minute | 2021-09-01 to 2022-09-02 | $63,062 | 1.36 | -$11,612 | 347 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 70 |
| optimization | CL | 80 Minute | 2021-09-01 to 2022-09-02 | $58,570 | 1.73 | -$14,300 | 169 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 156 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 24).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Range 36 | 2026-08-13 to 2026-11-13 | 6,842 | -$49,430 | -1.27 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): FDAX 37-minute bars; `Variable0=0`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `VmaPeriod=9`, `VmaVolatilityPeriod=9`, `FisherPeriod=10`, `CrossLookbackBars=1`.
- **To know before running it:** The author's recipe is for FDAX; the study carries it to NQ and ES as the reference there (same bars; distances that depend on the price level are converted). Reproducing the published High one-tick order fills requires historical tick data. The strategy evaluates signals on primary bar closes and adds no data series.
- **Comparison with the author's class:** 2,812 identical trades on NQ, 37-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.
