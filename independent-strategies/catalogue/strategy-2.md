# Strategy 2: the author's open-source classes

Written 2026-11-29 21:13 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-2.md`](../../strategies/strategy-2.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 2 Enhanced | NQ | Core | live | 88 | 1,820 | 38.5 | 1.05 | $26,605 | $302 | -$49,990 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 24). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy2`

*Version:* the author's release.

Strategy 2 uses the relationship between MACD and its signal line to select a direction when ADX crosses ADXR. An opposite entry can reverse the position, and the platform closes positions at the session boundary.

- **Entry rule:** With Calculate=Calculate.OnBarClose, both conditions read the primary series. EnterLong submits a market order when the current MACD line is greater than or equal to its current signal average and CrossAbove(ADX1, ADXR1, 1) is true. A separate EnterShort condition submits a market order when the MACD line is less than or equal to its signal average and CrossBelow(ADX1, ADXR1, 1) is true. Each cross has a one-bar lookback.
- **Exits:** A managed market entry in the opposite direction reverses an open position. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the native session-close exit. The class defines no price stop, profit target or separate signal-based exit.
- **Filters and limits:** The bar handler returns unless BarsInProgress is zero and CurrentBars[0] is at least 1. BarsRequiredToTrade=20, EntriesPerDirection=1, EntryHandling=EntryHandling.AllEntries and StartBehavior=StartBehavior.WaitUntilFlat. The source has no entry time window, weekday test or selectable direction.
- **Size:** Both entries pass Convert.ToInt32(DefaultQuantity) and an empty signal name. The source does not override DefaultQuantity or calculate size from profit, price or equity.
- **Documented set-up:** For March 1, 2021 through March 1, 2022 the author lists NQ 36-range bars in both directions. For December 1, 2021 through December 1, 2022 the equity-futures sheet lists EMD 49-minute, RTY 57-minute and NQ 35-minute bars with no strategy parameters. Both sheets give a 5 p.m. Eastern autoclose (4 p.m. Central) and a secondary one-tick series. The December 2022 instructions specify the CME US Index Futures ETH trading-hours template. The July 2022 update lists NQ 5-minute bars. The 2022 portfolio master list includes NQ 35-minute, RTY 72-minute, YM 111-minute and ES 113-minute rows. November 2022 reports list MES 106-minute and MGC 118-minute bars and compare CL 30-minute live trading with a 60-minute backtest. The April 1, 2022 through April 1, 2023 sheet lists ES 29-minute, NQ 32-minute, EMD and RTY 57-minute, M2K 31-minute and FDAX 41-minute bars. For September 2022 through September 2023, the Q3 chart lists EMD 56, NKD 52, KC 44, ZS 46, NG 58, MGC 45, BKNG 49 and MELI 32 minutes, with 100 shares on the two stocks. The Q2 2025 incubator lists ZB 88, RTY 78, NQ 84, GC 81 and CL 64 minutes. In April 2026 the Wave 2 experiment switched the original strategy on CL, NG and 6E from 29-minute to 33-minute charts. Wave 3 lists the plain strategy on NG 33-minute bars in May 2026. The source fixes MACD at fast 12, slow 26 and signal 9, ADX at 14 and ADXR at interval 10 and period 14.
- **Needs:** The class passes Close to the built-in MACD, ADX and ADXR indicators. It uses only the primary series and evaluates on bar close. The signal has no custom indicator or secondary tick-series dependency.
- **Limits:** MACD equality qualifies for either side when the corresponding ADX cross occurs. The source does not require a fresh MACD crossover. The sheet reports a secondary one-tick series. The author describes that series as a Strategy Analyzer High order fill setting in his testing instructions. Strategy2 reads only the primary series for signals.
- **Written from** (file and lines, as they stood on 2026-11-29): `content/strategy-descriptions/2021-01-14-automated-trading-strategy-2/index.md:2-5`, `content/strategy-descriptions/2021-01-14-automated-trading-strategy-2/index.md:56-79`, `downloads/gdrive/copy-of-strategy-2-nt8__1pO2V4-fQY31E1UoEHkstJ76LuC7X_JoO/src/Strategies/Strategy2.cs:26-57`, `downloads/gdrive/copy-of-strategy-2-nt8__1pO2V4-fQY31E1UoEHkstJ76LuC7X_JoO/src/Strategies/Strategy2.cs:59-94`, `downloads/gdrive/copy-of-strategy-2-nt8__1pO2V4-fQY31E1UoEHkstJ76LuC7X_JoO/src/Strategies/Strategy2.cs:624-646`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:1-1`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:11-13`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:2-2`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:9-15`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:11-11`, `strategies/strategy-2.md:37-37`, `strategies/strategy-2.md:50-56`, `content/newsletter/2026-01-08-automated-trading-strategy-2-updated/index.md:47-53`, `content/newsletter/2026-01-08-automated-trading-strategy-2-updated/index.md:63-65`, `content/ats-research/2021-07-21-july-update-our-automated-trading/index.md:81-83`, `content/the-mudder-report/2021-11-14-the-mudder-report-weekly-update-1172021/index.md:73-73`, `content/the-mudder-report/2022-12-12-the-mudder-report-20-120422-121022/index.md:139-139`, `content/newsletter/2022-07-14-automated-trading-strategies-july/index.md:109-111`, `content/strategy-descriptions/2022-10-01-automated-trading-strategy-55/index.md:53-53`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:110-110`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:198-198`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:244-249`, `content/the-mudder-report/2022-11-14-the-mudder-report-20-110622-111122/index.md:36-38`, `content/the-mudder-report/2022-11-21-the-mudder-report-20-111322-111822/index.md:81-81`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:2-2`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:8-15`, `downloads/gsheet/q2-2025-incubator__16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/sheets/01-q2-2025-incubator.csv:5-5`, `downloads/gsheet/q2-2025-incubator__16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/sheets/01-q2-2025-incubator.csv:39-42`, `content/ats-research/2026-04-04-wave-2-apm-experiment-update-reset/index.md:83-86`, `downloads/gdrive/wave2-experiment-guide-2__1VGqGO7igehELrxzfKRZke1itWr1YHlGr/Wave2_Experiment_Guide(2).txt:38-38`, `downloads/gdrive/wave2-experiment-guide-2__1VGqGO7igehELrxzfKRZke1itWr1YHlGr/Wave2_Experiment_Guide(2).txt:46-53`, `downloads/gdrive/wave2-experiment-guide-2__1VGqGO7igehELrxzfKRZke1itWr1YHlGr/Wave2_Experiment_Guide(2).txt:161-165`, `downloads/gdrive/w3-experiment-guide-4__1fIE8HIzzrtz8zPZiX9ZewtI_fxcVRGpK/W3_Experiment_Guide-4.txt:9-9`, `downloads/gdrive/w3-experiment-guide-4__1fIE8HIzzrtz8zPZiX9ZewtI_fxcVRGpK/W3_Experiment_Guide-4.txt:245-245`, `downloads/gdrive/w3-experiment-guide-4__1fIE8HIzzrtz8zPZiX9ZewtI_fxcVRGpK/W3_Experiment_Guide-4.txt:276-278`.

**Files.** [`Strategy2.cs`](../../downloads/gdrive/copy-of-strategy-2-nt8__1pO2V4-fQY31E1UoEHkstJ76LuC7X_JoO/src/Strategies/Strategy2.cs).

**The author's published back-tests and sheets.**

180 rows of the author's own result sheets and posts name this class (110 forward test, 37 backtest, 33 optimization), in 22 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest |  |  | 2022-09-08 to 2023-09-08 | $71,650 | 1.70 | -$17,410 | 162 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart-public-version__1KU_Q5AUl2omeytIEuGFYO5wjzdIPg24u/ATS Mudder Report, Q3 Backtest Performance Chart_Public Version.pdf` |
| backtest | EMD | 56 minute | 2022-09-08 to 2023-09-08 | $71,650 | 1.70 | -$17,410 | 162 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | BKNG | 49 minute | 2022-09-08 to 2023-09-08 | $39,800 | 2.86 | -$3,741 | 59 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | NG | 58 minute | 2022-09-08 to 2023-09-08 | $38,750 | 1.58 | -$6,810 | 169 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | MELI | 32 minute | 2022-09-08 to 2023-09-08 | $29,800 | 1.75 | -$7,097 | 97 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | KC | 44 minute | 2022-09-08 to 2023-09-08 | $18,732 | 2.31 | -$3,581 | 96 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 111).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 36 | 2019-01-01 to 2026-11-13 | 2,159 | -$55,235 | -0.14 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): EMD 49-minute bars; no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSignalPeriod=9`, `AdxPeriod=14`, `AdxrInterval=10`, `AdxrPeriod=14`, `CrossLookbackBars=1`.
- **To know before running it:** documented on EMD. needs tick data: reproducing the published one-tick High order fills requires historical ticks. The entry signals use only the primary minute bars.
- **State:** installed; the trade-list comparison with the author's class is queued.
