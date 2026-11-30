# Strategy 59: the author's open-source classes

Written 2026-11-30 16:25 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-59.md`](../../strategies/strategy-59.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 59 | NQ | Observe | live | 2 | 1 | 100 | 999 | $15,170 | $7,585 | $0 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 43). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy59`

*Version:* the author's release.

Strategy 59 combines the entry conditions of Strategies 2, 3 and 6 across three bar series. It enters long or short when the primary stochastic signals, the 120-minute PFE slope and the 35-minute MACD and directional-strength signals agree.

- **Entry rule:** On each primary bar close, enter long at market when DoubleStochasticsinput(PFE(Close,14,10),10)[0] is at or above DStop, primary DoubleStochastics(Close,10).K and 120-minute PFE(14,10) are both strictly rising, the current 35-minute MACD(12,26,9) is at or above its signal line, and ADX(14) crosses above ADXR(interval 10, period 14) with lookback 1. Enter short at market when the first oscillator is at or below Dsbottom, both rising tests are false, MACD is at or below its signal line and ADX crosses below ADXR with lookback 1. Both entries use the primary series.
- **Exits:** An opposite managed market entry can reverse the position. The native session exit is enabled with IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30. The class submits no other exits, stops or targets.
- **Filters and limits:** Calculate=Calculate.OnBarClose and BarsRequiredToTrade=20. The strategy returns unless BarsInProgress is zero and all three series have a current bar index of at least 1. DStop=90 and Dsbottom=10 are inclusive oscillator thresholds. There is no intraday entry window.
- **Size:** EnterLong and EnterShort use DefaultQuantity converted to an integer. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. The author illustrates one contract.
- **Documented set-up:** The December 2022 release illustrates NQ on 45-minute bars with one contract. Its results chart also gives 52-minute bars for ES, M2K and YM, 58-minute bars for EMD and MYM, and 11-minute bars for MES. The master sheet lists NQ 45-minute and RTY 29-minute bars, both with DStop=90, Dsbottom=10 and Period=14. Its table header specifies a 5 p.m. Eastern autoclose (4 p.m. Central). On August 2, 2023 the author announced NQ 52-minute and ES 56-minute charts. The September 2023 Q3 sheet lists NQ 56-minute and YM 52-minute charts with the same 90/10/14 inputs. The Q3 sheet gives no intraday entry window.
- **Needs:** The source adds two NQ 06-23 Last series, 120-minute for PFE and 35-minute for MACD, ADX and ADXR. It uses NinjaTrader PFE, DoubleStochastics, MACD, ADX and ADXR plus the bundled DoubleStochasticsinput, which accepts the primary PFE as its input. The strategy adds no tick series.
- **Limits:** The release describes strict thresholds and falling indicators on shorts. In the source, equality qualifies at both oscillator and MACD thresholds, and a flat slope satisfies each short-side IsRising test. Period=14 is declared and assigned but never read by the trading logic. The master sheet describes a secondary one-tick series for its backtests. The released class configures only the two added minute series.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-59.md:19-31`, `strategies/strategy-59.md:32-41`, `strategies/strategy-59.md:39-49`, `content/strategy-descriptions/2022-12-16-automated-trading-strategy-59/index.md:79-93`, `content/strategy-descriptions/2022-12-16-automated-trading-strategy-59/index.md:95-97`, `data/ocr/f5f1fd3aa7314590be4e7fb09265f428a63a1c7ff55d781ae44e8be8fe81d709.txt:4-7`, `data/ocr/f5f1fd3aa7314590be4e7fb09265f428a63a1c7ff55d781ae44e8be8fe81d709.txt:9-12`, `content/strategy-descriptions/2022-12-16-automated-trading-strategy-59/index.md:97-107`, `content/strategy-descriptions/2022-12-16-automated-trading-strategy-59/index.md:119-135`, `content/strategy-descriptions/2022-12-16-automated-trading-strategy-59/index.md:141-167`, `content/strategy-descriptions/2022-12-16-automated-trading-strategy-59/index.md:189-193`, `downloads/gdrive/copy-of-strategy-59__1XcV-OTd5UH3AyB7dAsIV9sf_8HRfB94P/src/Strategies/Strategy59.cs:39-80`, `downloads/gdrive/copy-of-strategy-59__1XcV-OTd5UH3AyB7dAsIV9sf_8HRfB94P/src/Strategies/Strategy59.cs:84-114`, `downloads/gdrive/copy-of-strategy-59__1XcV-OTd5UH3AyB7dAsIV9sf_8HRfB94P/src/Strategies/Strategy59.cs:116-137`, `downloads/gdrive/copy-of-strategy-59__1XcV-OTd5UH3AyB7dAsIV9sf_8HRfB94P/src/Indicators/DoubleStochasticsinput.cs:45-69`, `downloads/gdrive/copy-of-strategy-59__1XcV-OTd5UH3AyB7dAsIV9sf_8HRfB94P/src/Indicators/DoubleStochasticsinput.cs:72-95`, `downloads/gdrive/copy-of-strategy-59__1XcV-OTd5UH3AyB7dAsIV9sf_8HRfB94P/src/Indicators/@ADXR.cs:84-95`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:1-1`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:113-114`, `content/the-mudder-report/2023-08-02-the-mudder-report-30-7923-72823-week/index.md:144-145`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:1-6`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:92-93`, `content/newsletter/2023-09-26-automated-trading-strategies-q3-2023/index.md:2-5`, `content/newsletter/2023-09-26-automated-trading-strategies-q3-2023/index.md:43-45`.

**Files.** [`Strategy59.cs`](../../downloads/gdrive/copy-of-strategy-59__1XcV-OTd5UH3AyB7dAsIV9sf_8HRfB94P/src/Strategies/Strategy59.cs), [`DoubleStochasticsinput.cs`](../../downloads/gdrive/copy-of-strategy-59__1XcV-OTd5UH3AyB7dAsIV9sf_8HRfB94P/src/Indicators/DoubleStochasticsinput.cs), [`@ADX.cs`](../../downloads/gdrive/copy-of-strategy-59__1XcV-OTd5UH3AyB7dAsIV9sf_8HRfB94P/src/Indicators/@ADX.cs), [`@ADXR.cs`](../../downloads/gdrive/copy-of-strategy-59__1XcV-OTd5UH3AyB7dAsIV9sf_8HRfB94P/src/Indicators/@ADXR.cs), [`@DoubleStochastics.cs`](../../downloads/gdrive/copy-of-strategy-59__1XcV-OTd5UH3AyB7dAsIV9sf_8HRfB94P/src/Indicators/@DoubleStochastics.cs), [`@EMA.cs`](../../downloads/gdrive/copy-of-strategy-59__1XcV-OTd5UH3AyB7dAsIV9sf_8HRfB94P/src/Indicators/@EMA.cs), [`@MACD.cs`](../../downloads/gdrive/copy-of-strategy-59__1XcV-OTd5UH3AyB7dAsIV9sf_8HRfB94P/src/Indicators/@MACD.cs), [`@MAX.cs`](../../downloads/gdrive/copy-of-strategy-59__1XcV-OTd5UH3AyB7dAsIV9sf_8HRfB94P/src/Indicators/@MAX.cs), [`@MIN.cs`](../../downloads/gdrive/copy-of-strategy-59__1XcV-OTd5UH3AyB7dAsIV9sf_8HRfB94P/src/Indicators/@MIN.cs), [`@PFE.cs`](../../downloads/gdrive/copy-of-strategy-59__1XcV-OTd5UH3AyB7dAsIV9sf_8HRfB94P/src/Indicators/@PFE.cs). Calls the author's indicator `DoubleStochasticsinput`.

**The author's published back-tests and sheets.**

68 rows of the author's own result sheets and posts name this class (60 forward test, 8 backtest), in 16 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 56 minute | 2022-09-08 to 2023-09-08 | $25,135 | 2.44 | -$8,124 | 25 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart-public-version__1KU_Q5AUl2omeytIEuGFYO5wjzdIPg24u/ATS Mudder Report, Q3 Backtest Performance Chart_Public Version.pdf`; the same result in `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | YM | 52 minute | 2022-09-08 to 2023-09-08 | $10,345 | 2.31 | -$3,540 | 22 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | NQ | 52 minute | 2022-07-01 to 2023-07-01 | $37,465 | 7.16 | -$3,260 | 24 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | ES | 56 minute | 2022-07-01 to 2023-07-01 | $18,262 | 5.57 | -$2,275 | 21 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | NQ | 45 minute | 2021-12-01 to 2022-12-01 | $64,905 | 3.90 | -$10,045 | 35 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:113` |
| backtest | RTY | 29 minute | 2021-12-01 to 2022-12-01 | $22,040 | 4.18 | -$2,680 | 36 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:114` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 34).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 45 | 2019-01-01 to 2026-11-13 | 286 | $79,925 | 0.59 |  |

The class at its code defaults with one change: the contract month written into its code (`NQ 06-23`) replaced by the current one, as the author tells subscribers to do (the file as downloaded makes 172 trades there), on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 45-minute bars; `DStop=90`, `Dsbottom=10`, `Period=14`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `PrimaryPfePeriod=14`, `PrimaryPfeSmooth=10`, `PfeStochPeriod=10`, `PriceStochPeriod=10`, `TrendPfePeriod=14`, `TrendPfeSmooth=10`, `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSignalPeriod=9`, `AdxPeriod=14`, `AdxrInterval=10`, `AdxrPeriod=14`, `AdxCrossLookback=1`.
- **To know before running it:** The added data series follows the market on the chart (the author's code fixes one contract). Uses the author's indicator DoubleStochasticsinput. For trade-list parity, use NQ 12-26 as the primary with matching Last history and trading hours for the two added series.
- **Comparison with the author's class:** 286 identical trades on NQ, 45-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (Standard fills too, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.
