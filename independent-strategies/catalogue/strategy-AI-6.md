# Strategy AI-6: the author's open-source classes

Written 2026-11-30 15:14 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

The forward-test table saved on 2026-11-17 has no deployment of this strategy number.

## Classes

### `AIStrategy6ShortandLong`

*Version:* the author's release.

The strategy buys when a bar’s high-low range crosses above a fixed point threshold and sells short when it crosses below the same level. It pairs each entry with an exit for the opposite side and applies a percentage parabolic stop.

- **Entry rule:** On each primary bar update after the warm-up check, Range reads High[0] minus Low[0]. CrossAbove compares that series with 148.000000000026 using a one-bar look-back. A cross to strictly above the threshold calls EnterLong() followed by ExitShort(). Otherwise CrossBelow tests for a cross to strictly below the same threshold over one bar and calls EnterShort() followed by ExitLong(). All four calls submit managed market orders when applicable. The class inherits the platform calculation mode.
- **Exits:** The class configures SetParabolicStop in CalculationMode.Percent at 0.005 (0.5%) for both sides. A range cross below the threshold requests a long exit after the short entry call. A cross above requests a short exit after the long entry call. The class specifies no profit target or timed exit and leaves session-close handling at the platform default.
- **Filters and limits:** The method returns while CurrentBars[0] < BarsRequiredToTrade, allowing evaluation at equality. The class supplies no session, weekday, position or P&L filter. Its explicit defaults include IncludeTradeHistoryInBacktest=false, IsInstantiatedOnEachOptimizationIteration=true, MaximumBarsLookBack=MaximumBarsLookBack.TwoHundredFiftySix and SupportsOptimizationGraph=false.
- **Size:** EnterLong() and EnterShort() omit quantity and use the strategy's default order quantity. The source defines no sizing parameter or rule to increase quantity.
- **Documented set-up:** The completed Q4 2024 portfolio sheet lists this class twice on NQ, on 12-minute and 7-minute bars, during the September 19 to December 19 forward test. Both parameter cells are blank. The source sets the threshold, one-bar crossing window and 0.5% stop internally. The sources give no class-specific session window.
- **Needs:** The primary price series supplies NinjaTrader’s built-in Range indicator. A copy of the indicator is included in the download and the strategy adds it to the chart. There is no added data series or explicit tick-data dependency.
- **Limits:** The author numbers the AI-generated strategies separately from the regular ATS series. The strategy passes 148.000000000026 to NinjaTrader’s crossover methods. The source does not say how those methods handle equality or floating-point tolerance.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/ats-research/2024-09-15-2024-q4-forward-test-update/index.md:2-5`, `content/ats-research/2024-09-15-2024-q4-forward-test-update/index.md:214-218`, `content/ats-research/2024-09-15-2024-q4-forward-test-update/index.md:234-236`, `content/strategy-descriptions/2021-08-06-strategy-descriptions/index.md:279-295`, `strategies/strategy-70.md:47-47`, `content/strategy-descriptions/2021-08-06-strategy-descriptions/index.md:319-319`, `content/newsletter/2022-05-26-frequently-asked-questions/index.md:121-121`, `downloads/gsheet/q4-2024-complete-q1-2025-forward-test-subscribers__1KgztI4jSp_64GbN_EPsuarWHVyRu5X93sdRsAtwhO1I/sheets/01-q4-forward-test-csv.csv:1-4`, `downloads/gdrive/ai6and9longshort__1BmDjve_TehJ3dwTkNgaVDM8tDdOoVDOB/src/Strategies/AIStrategy6ShortandLong.cs:22-48`, `downloads/gdrive/ai6and9longshort__1BmDjve_TehJ3dwTkNgaVDM8tDdOoVDOB/src/Strategies/AIStrategy6ShortandLong.cs:50-67`, `downloads/gdrive/ai6and9longshort__1BmDjve_TehJ3dwTkNgaVDM8tDdOoVDOB/src/Indicators/@Range.cs:2-3`, `downloads/gdrive/ai6and9longshort__1BmDjve_TehJ3dwTkNgaVDM8tDdOoVDOB/src/Indicators/@Range.cs:28-33`, `downloads/gdrive/ai6and9longshort__1BmDjve_TehJ3dwTkNgaVDM8tDdOoVDOB/src/Indicators/@Range.cs:48-51`, `content/ats-research/2024-12-31-the-last-mudder-report-of-2024/index.md:2-5`, `content/ats-research/2024-12-31-the-last-mudder-report-of-2024/index.md:68-69`.

**Files.** [`AIStrategy6ShortandLong.cs`](../../downloads/gdrive/ai6and9longshort__1BmDjve_TehJ3dwTkNgaVDM8tDdOoVDOB/src/Strategies/AIStrategy6ShortandLong.cs), [`@Range.cs`](../../downloads/gdrive/ai6and9longshort__1BmDjve_TehJ3dwTkNgaVDM8tDdOoVDOB/src/Indicators/@Range.cs).

**The author's published back-tests and sheets.**

24 rows of the author's own result sheets and posts name this class (24 forward test), in 3 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | NQ | 12 minute | 2024-09-19 to 2024-12-19 | $3,915 | 1.51 |  |  | `downloads/gsheet/q4-2024-complete-q1-2025-forward-test-subscribers__1KgztI4jSp_64GbN_EPsuarWHVyRu5X93sdRsAtwhO1I/Q4 2024 (Complete) & Q1 2025 Forward Test (Subscribers).xlsx`, sheet "Q4 Forward Test.csv", row 3 |
| forward test | NQ | 12 minute | 2024-09-19 to 2024-12-19 | $3,915 | 1.51 |  |  | `downloads/gsheet/q4-2024-q1-2025-forward-test-week10-subscribers__1YfYEN9xyNyoGt_q1nCLMIIjLYNnOvSCjs8g07spIfC8/Q4 2024 & Q1 2025 Forward Test_week10 (Subscribers).xlsx`, sheet "Q4 Forward Test.csv", row 3 |
| forward test | NQ | 12 minute | 2024-09-19 to 2024-12-19 | $3,915 | 1.51 |  |  | `downloads/gsheet/q4-2024-q1-2025-forward-test-week5-subscribers__1RQBAhc73TMhFr7BnHKNAnHHZaU7ZF19nS1rwr6POI24/Q4 2024 & Q1 2025 Forward Test_week5 (Subscribers).xlsx`, sheet "Q4 Forward Test.csv", row 3 |
| forward test | NQ | 7 minute | 2024-09-19 to 2024-12-19 | -$3,475 | 0.59 |  |  | `downloads/gsheet/q4-2024-complete-q1-2025-forward-test-subscribers__1KgztI4jSp_64GbN_EPsuarWHVyRu5X93sdRsAtwhO1I/Q4 2024 (Complete) & Q1 2025 Forward Test (Subscribers).xlsx`, sheet "Q4 Forward Test.csv", row 4 |
| forward test | NQ | 7 minute | 2024-09-19 to 2024-12-19 | -$3,475 | 0.59 |  |  | `downloads/gsheet/q4-2024-q1-2025-forward-test-week10-subscribers__1YfYEN9xyNyoGt_q1nCLMIIjLYNnOvSCjs8g07spIfC8/Q4 2024 & Q1 2025 Forward Test_week10 (Subscribers).xlsx`, sheet "Q4 Forward Test.csv", row 4 |
| forward test | NQ | 7 minute | 2024-09-19 to 2024-12-19 | -$3,475 | 0.59 |  |  | `downloads/gsheet/q4-2024-q1-2025-forward-test-week5-subscribers__1RQBAhc73TMhFr7BnHKNAnHHZaU7ZF19nS1rwr6POI24/Q4 2024 & Q1 2025 Forward Test_week5 (Subscribers).xlsx`, sheet "Q4 Forward Test.csv", row 4 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 5 | 2019-01-01 to 2026-11-13 | 879 | $12,850 | 0.07 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 12-minute bars; no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `ParabolicStopFraction=0.005`, `RangeThresholdPoints=148.000000000026`, `CrossLookbackBars=1`.
- **To know before running it:** The queue formatter writes the Optimized parity threshold as 148.0. Use the exact text 148.000000000026 in Optimized parity and unscaled final reference runs. For every stage 1 grid chunk, retain its exact first RangeThresholdPoints value from stage1. Use that value for both endpoints of a singleton, or use the original step of 12 on NQ or 2.4 on ES when varied. The full-grid minima are 88.000000000026 and 17.6000000000052 respectively. Preserve the selected grid threshold in finalist runs, including the micros. Rounding can affect comparisons when the bar range equals the rounded threshold.
- **Comparison with the author's class:** 1,544 identical trades on NQ, 12-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.
