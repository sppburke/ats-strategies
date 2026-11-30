# Strategy 70: the author's open-source classes

Written 2026-11-30 10:51 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-70.md`](../../strategies/strategy-70.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Auto Strategy 47 | NQ | Core | armed | 112 | 76 | 53.9 | 1.12 | $22,910 | $205 | -$73,405 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 27). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `AutoStrategy`

*Version:* the author's release.

AutoStrategy buys when the average of a 14-period RSI crosses above 34. A percentage-based parabolic stop manages the long position.

- **Entry rule:** On a primary bar update under the inherited calculation schedule, CrossAbove(RSI(14, 3).Values[1], 34, 1) tests for an upward crossing in the current one-bar lookback. Values[1] is the averaged RSI plot. The crossing must finish strictly above 34. Touching 34 or staying above it across consecutive bars does not trigger a fresh crossing. When the test passes, EnterLong() submits a managed market buy. The class has no short order or explicit flat-position check.
- **Exits:** State.Configure calls SetParabolicStop(CalculationMode.Percent, 0.02). The managed parabolic stop starts at a distance of 2% of entry price. The source supplies no explicit profit target, reverse entry, timed exit, or override of the platform's session-close handling.
- **Filters and limits:** The strategy returns while CurrentBars[0] < BarsRequiredToTrade. It checks the signal starting at equality. The source imposes no intraday or weekday restriction. It assigns IncludeTradeHistoryInBacktest=false, IsInstantiatedOnEachOptimizationIteration=true, MaximumBarsLookBack=MaximumBarsLookBack.TwoHundredFiftySix and SupportsOptimizationGraph=false.
- **Size:** EnterLong() passes no quantity. The platform supplies the default strategy quantity. The source defines no sizing formula or quantity parameter.
- **Documented set-up:** The July 2023 release tested July 1, 2022 through July 1, 2023. For September 2023 contracts the table gives ES and MES at 38 minutes, NQ at 53 and MNQ at 60. It also gives HG and MHG at 21 minutes, M2K at 26, MYM at 31, YM at 34 and RTY at 38. The Q1 2024 backtest sheet lists Strategy 70 (AI 1) on NQ at 58 minutes. The Q3 2024 forward-test sheet and October 14 Q4 portfolio show AutoStrategy on NQ 09-24 at 58 minutes. The completed Q4 sheet for September 19 to December 19, 2024 repeats the 58-minute period. Those rows supply no class-specific session window or parameter override.
- **Needs:** The strategy uses NinjaTrader RSI on its primary input and adds RSI(14, 3) and RSI(14, 1) to the chart. Only RSI(14, 3).Values[1] feeds the entry. It adds no secondary data series and requests no tick data.
- **Limits:** The second RSI's smoothing length of 1 affects only its plotted display. The class leaves calculation timing, session close and order fills to NinjaTrader. The deployment rows do not specify overrides for those controls.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2023-07-28-automated-trading-strategy-70/index.md:1-5`, `content/strategy-descriptions/2023-07-28-automated-trading-strategy-70/index.md:246-258`, `content/strategy-descriptions/2023-07-28-automated-trading-strategy-70/index.md:284`, `content/strategy-descriptions/2023-07-28-automated-trading-strategy-70/index.md:294-296`, `strategies/strategy-70.md:18-29`, `strategies/strategy-70.md:39-48`, `data/manifests/images.json:13788-13795`, `data/ocr/29c139bb90a3a04aa85b645e8592febcb86801133f15c5b4fa1e484628312063.txt:1-11`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:2-3`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:53`, `downloads/gsheet/ats-q3-2024-forward-test__1dCqpeiRSG014QdWqWfdqU5MN4tbOU4nUAZRTTVbV4HE/sheets/01-v1.csv:1`, `downloads/gsheet/ats-q3-2024-forward-test__1dCqpeiRSG014QdWqWfdqU5MN4tbOU4nUAZRTTVbV4HE/sheets/01-v1.csv:159`, `content/ats-research/2024-10-14-mudder-report-2024-q4-forward-test/index.md:1-3`, `content/ats-research/2024-10-14-mudder-report-2024-q4-forward-test/index.md:53-57`, `data/manifests/images.json:11208-11216`, `data/ocr/0a92f0f16cb62aaa7604c19d367325433b567567964af35c60b07cc87daf6144.txt:1-6`, `downloads/gsheet/q4-2024-complete-q1-2025-forward-test-subscribers__1KgztI4jSp_64GbN_EPsuarWHVyRu5X93sdRsAtwhO1I/sheets/01-q4-forward-test-csv.csv:1-2`, `downloads/gsheet/q4-2024-complete-q1-2025-forward-test-subscribers__1KgztI4jSp_64GbN_EPsuarWHVyRu5X93sdRsAtwhO1I/sheets/01-q4-forward-test-csv.csv:7`, `content/ats-research/2024-12-31-the-last-mudder-report-of-2024/index.md:4-5`, `content/ats-research/2024-12-31-the-last-mudder-report-of-2024/index.md:50-54`, `content/ats-research/2024-12-31-the-last-mudder-report-of-2024/index.md:69-69`, `content/ats-research/2024-12-31-the-last-mudder-report-of-2024/index.md:88-88`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Strategies/AutoStrategy.cs:28-54`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Strategies/AutoStrategy.cs:57-68`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Indicators/@RSI.cs:53-57`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Indicators/@RSI.cs:63-66`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Indicators/@RSI.cs:117-135`.

**Files.** [`AutoStrategy.cs`](../../downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Strategies/AutoStrategy.cs), [`@RSI.cs`](../../downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Indicators/@RSI.cs).

**The author's published back-tests and sheets.**

21 rows of the author's own result sheets and posts name this class (20 forward test, 1 backtest), in 9 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 58 minute | 2022-12-22 to 2023-12-22 | $34,075 | 2.00 | -$8,600 | 61 | `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 53 |
| forward test | NQ |  |  | $8,495 |  |  | 21 | `downloads/gslides/the-mudder-report-6-21-24__1xNJFTugra_IHrwE122_hUI6u3ohJT8z3hBEN89bSPHE/THe Mudder Report 6_21_24.pdf`; the same result in `downloads/gslides/the-mudder-report-6-21-24__1xNJFTugra_IHrwE122_hUI6u3ohJT8z3hBEN89bSPHE/THe Mudder Report 6_21_24.pdf` |
| forward test |  | 58 minute | 2024-09-19 to 2024-12-19 | -$9,505 | 0.12 |  |  | `downloads/gsheet/q4-2024-complete-q1-2025-forward-test-subscribers__1KgztI4jSp_64GbN_EPsuarWHVyRu5X93sdRsAtwhO1I/Q4 2024 (Complete) & Q1 2025 Forward Test (Subscribers).xlsx`, sheet "Q4 Forward Test.csv", row 7 |
| forward test |  |  | 2024-09-19 to 2024-12-19 | -$9,505 |  |  |  | `downloads/gsheet/q4-2024-complete-q1-2025-forward-test-subscribers__1KgztI4jSp_64GbN_EPsuarWHVyRu5X93sdRsAtwhO1I/Q4 2024 (Complete) & Q1 2025 Forward Test (Subscribers).xlsx`, sheet "Q4 Qty & Bar Graph", row 53 |
| forward test |  | 58 minute | 2024-09-19 to 2024-12-19 | -$9,505 | 0.12 |  |  | `downloads/gsheet/q4-2024-q1-2025-forward-test-week10-subscribers__1YfYEN9xyNyoGt_q1nCLMIIjLYNnOvSCjs8g07spIfC8/Q4 2024 & Q1 2025 Forward Test_week10 (Subscribers).xlsx`, sheet "Q4 Forward Test.csv", row 7 |
| forward test |  |  | 2024-09-19 to 2024-12-19 | -$9,505 |  |  |  | `downloads/gsheet/q4-2024-q1-2025-forward-test-week10-subscribers__1YfYEN9xyNyoGt_q1nCLMIIjLYNnOvSCjs8g07spIfC8/Q4 2024 & Q1 2025 Forward Test_week10 (Subscribers).xlsx`, sheet "Q4 Qty & Bar Graph", row 53 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 10).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 52 | 2019-01-01 to 2026-11-13 | 553 | $94,890 | 0.42 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 58-minute bars; no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `ParabolicStopFraction=0.02`, `RsiPeriod=14`, `RsiSmooth=3`, `RsiCrossLevel=34`, `CrossLookbackBars=1`.
- **Comparison with the author's class:** 524 identical trades on NQ, 58-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** search finished; the final comparison runs are queued.

### `AutoStrategy63`

*Version:* the author's release.

Trades only the short side when a bar closes at the high so far in the trading day. The strategy requests an exit when the close reaches or exceeds the first daily pivot resistance level, R1.

- **Entry rule:** On each OnBarUpdate after the primary series passes its warm-up check, compare the current trading-day high with Close[0]. If ApproxCompare returns zero, call EnterShort() to submit a market order. The current bar contributes to the high, and the test allows a tie with an earlier high.
- **Exits:** After the entry test, independently compare current daily R1 with Close[0]. If ApproxCompare returns zero or less, call ExitShort() for a market exit. The intraday-data pivot uses the preceding trading day to compute R1 as twice the average of its high, low and close minus its low. The class defines no explicit stop, target or timed exit.
- **Filters and limits:** The strategy returns while CurrentBars[0] is below BarsRequiredToTrade and starts checking on equality. There is no explicit position, time-of-day or weekday filter. IncludeTradeHistoryInBacktest=false, IsInstantiatedOnEachOptimizationIteration=true, MaximumBarsLookBack=MaximumBarsLookBack.TwoHundredFiftySix and SupportsOptimizationGraph=false.
- **Size:** EnterShort() supplies no explicit quantity, so the platform supplies the order size. ExitShort() also omits a quantity. The source does not set a size or change it after a trade.
- **Documented set-up:** The July 28, 2023 release tested a custom market list from July 1, 2022 to July 1, 2023. The AI 5 table includes 57-minute NQ, 39-minute ES, 40-minute MNQ and 58-minute MES bars. The September 26 Q3 sheet lists 13-minute NQ and MNQ bars for September 8, 2022 through September 8, 2023. It gives no clock window or parameter overrides for either row. The May 28, 2024 forward-test update also lists NQ and ES for AI 5. Its sheet gives instruments and first entry dates without specifying bar periods.
- **Needs:** The strategy charts the NinjaTrader indicators CurrentDayOHL and Pivots and reads plot 1 of each. CurrentDayOHL uses the trading day of the intraday series. Pivots uses PivotRange.Daily and HLCCalculationMode.CalcFromIntradayData, so it uses the primary intraday bars. The class adds no series, tick-data feed or custom indicator.
- **Limits:** The entry and exit are separate checks and can both issue requests on the same bar. The class leaves Calculate and session-close handling at the inherited strategy settings.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-70.md:20-29`, `strategies/strategy-70.md:46-46`, `content/strategy-descriptions/2023-07-28-automated-trading-strategy-70/index.md:252-254`, `content/strategy-descriptions/2023-07-28-automated-trading-strategy-70/index.md:272-274`, `content/strategy-descriptions/2023-07-28-automated-trading-strategy-70/index.md:284-284`, `data/ocr/e1ecf6d4f5e10a407823bd31c2b6dc70a5308cc83e912c07d19d02760ea53ccf.txt:1-9`, `content/newsletter/2023-09-26-automated-trading-strategies-q3-2023/index.md:2-4`, `content/newsletter/2023-09-26-automated-trading-strategies-q3-2023/index.md:20-24`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:1-6`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:111-112`, `content/the-mudder-report/2023-11-28-the-mudder-report-40-forward-test-1ec/index.md:71-73`, `content/the-mudder-report/2023-11-28-the-mudder-report-40-forward-test-1ec/index.md:94-96`, `downloads/gsheet/mudder-report-11-27__1jSWk3LdPbtzOQM_hr3x1JfAoBvSg23i8KQJg7LwKpQ8/sheets/01-copy-of-copy-of-pivot-table-1.csv:187-193`, `content/ats-research/2024-05-28-mudder-report-ats-forward-test-update/index.md:2-4`, `content/ats-research/2024-05-28-mudder-report-ats-forward-test-update/index.md:79-79`, `downloads/gsheet/24-subscribers__1TH6zsM8gpFaLhxUAWUFaCy6ubFN-PXKNahNa0K8ItDY/sheets/01-sheet1.csv:1-1`, `downloads/gsheet/24-subscribers__1TH6zsM8gpFaLhxUAWUFaCy6ubFN-PXKNahNa0K8ItDY/sheets/01-sheet1.csv:369-374`, `forwardtest/README.md:9-11`, `forwardtest/book.csv:1-257`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Strategies/AutoStrategy63.cs:29-53`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Strategies/AutoStrategy63.cs:56-70`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Indicators/@CurrentDayOHL.cs:83-107`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Indicators/@CurrentDayOHL.cs:119-124`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Indicators/@Pivots.cs:90-96`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Indicators/@Pivots.cs:180-205`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Indicators/@Pivots.cs:216-225`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Indicators/@Pivots.cs:369-374`.

**Files.** [`AutoStrategy63.cs`](../../downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Strategies/AutoStrategy63.cs).

**The author's published back-tests and sheets.**

18 rows of the author's own result sheets and posts name this class (14 forward test, 4 backtest), in 4 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 13 minute | 2022-09-08 to 2023-09-08 | $38,120 | 3.56 | -$3,640 | 33 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart-public-version__1KU_Q5AUl2omeytIEuGFYO5wjzdIPg24u/ATS Mudder Report, Q3 Backtest Performance Chart_Public Version.pdf`; the same result in `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | MNQ | 13 minute | 2022-09-08 to 2023-09-08 | $3,275 | 3.76 | -$589 | 25 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| forward test | RTY |  |  | $3,660 |  |  |  | `downloads/gsheet/mudder-report-11-27__1jSWk3LdPbtzOQM_hr3x1JfAoBvSg23i8KQJg7LwKpQ8/Mudder Report 11_27.xlsx`, sheet "Copy of Copy of Pivot Table 1", row 192 |
| forward test | MNQ |  |  | $2,534 |  |  |  | `downloads/gsheet/mudder-report-11-27__1jSWk3LdPbtzOQM_hr3x1JfAoBvSg23i8KQJg7LwKpQ8/Mudder Report 11_27.xlsx`, sheet "Copy of Copy of Pivot Table 1", row 190 |
| forward test |  |  |  | $2,430 |  |  |  | `downloads/gsheet/mudder-report-11-27__1jSWk3LdPbtzOQM_hr3x1JfAoBvSg23i8KQJg7LwKpQ8/Mudder Report 11_27.xlsx`, sheet "Copy of Copy of Pivot Table 1", row 26 |
| forward test | ES |  |  | $950 |  |  |  | `downloads/gsheet/mudder-report-11-27__1jSWk3LdPbtzOQM_hr3x1JfAoBvSg23i8KQJg7LwKpQ8/Mudder Report 11_27.xlsx`, sheet "Copy of Copy of Pivot Table 1", row 187 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 16).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 52 | 2019-01-01 to 2026-11-13 | 81 | $41,455 | 0.43 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 13-minute bars; no settings.
- **Comparison with the author's class:** 312 identical trades on NQ, 13-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.

### `AutoStrategy67`

*Version:* the author's release.

AutoStrategy67 buys when a bar's high-minus-low range crosses above a fixed threshold. A native percentage-based parabolic stop manages the long position.

- **Entry rule:** On each OnBarUpdate, the class returns while CurrentBars[0] is below BarsRequiredToTrade. Once eligible, it calls EnterLong() for a market buy when CrossAbove(Range(), 148.000000000026, 1) detects an upward cross within one bar. Range() uses High[0] minus Low[0] on the primary series. The threshold is strictly above 148 points, so a range of exactly 148 points is still below it. The class inherits the platform's calculation timing.
- **Exits:** In State.Configure the class calls SetParabolicStop(CalculationMode.Percent, 0.005), establishing a 0.5% initial parabolic stop distance. NinjaTrader manages subsequent stop adjustments. The source defines no profit target, explicit market exit, time exit or short entry. Session-close handling is inherited.
- **Filters and limits:** The BarsRequiredToTrade check permits evaluation at equality. The class provides no adjustable signal settings, session window, day-of-week filter or flat-position check. It sets MaximumBarsLookBack=MaximumBarsLookBack.TwoHundredFiftySix and leaves entry handling to the platform.
- **Size:** EnterLong() uses NinjaTrader's default order quantity. The source supplies no explicit contract count or position-sizing formula.
- **Documented set-up:** The July 2023 release tested July 1, 2022 through July 1, 2023. It shows NQ and MNQ on 24-minute bars, MYM on 17-minute bars, RTY on 16-minute bars and YM on 12-minute bars. The September 2023 sheet again lists 24-minute NQ and MNQ. In November 2023 the author described the parabolic stop as 0.5% and rounded the range threshold to 148. The Q1 2024 sheet lists 7-, 12- and 21-minute NQ for its December 22, 2022 to December 22, 2023 backtest. The Q2 sheet lists 1-, 2- and 3-minute NQ and MNQ for January 1 to March 22, 2024. The Q3 2024 forward-test table lists 7-, 12- and 21-minute NQ. The Q4 forward test ran from September 19 to December 19, 2024 and retained the original strategy on 7- and 12-minute NQ. Those rows label the strategy AIStrategy67 and leave the parameter column blank. The source specifies no intraday window.
- **Needs:** The built-in NinjaTrader Range indicator supplies the entry series and is also added to the chart in State.DataLoaded. Its source is included in the release. The strategy uses only the primary series and requests no intrabar tick series.
- **Limits:** The original class does not specify a numeric BarsRequiredToTrade, a Calculate mode, a session template or a session-close setting. It sets IncludeTradeHistoryInBacktest=false, IsInstantiatedOnEachOptimizationIteration=true and SupportsOptimizationGraph=false. The author's general backtest guidance specifies High tick-based fills. The Q4 forward-test rows give no historical fill-resolution setting. The extra digits in the coded threshold matter when inspecting crossings near 148 points.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-70.md:16-29`, `strategies/strategy-70.md:38-48`, `content/strategy-descriptions/2023-07-28-automated-trading-strategy-70/index.md:2-5`, `content/strategy-descriptions/2023-07-28-automated-trading-strategy-70/index.md:252-256`, `content/strategy-descriptions/2023-07-28-automated-trading-strategy-70/index.md:276-284`, `data/ocr/c3a4e123556de79188e92d0f4eb38c78d66c5eeeea8ea216f8458dd7a34ac69b.txt:1-5`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:2`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:113-114`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:2-3`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:59-61`, `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/sheets/01-3-m.csv:1-3`, `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/sheets/01-3-m.csv:42-47`, `downloads/gsheet/ats-q3-2024-forward-test__1dCqpeiRSG014QdWqWfdqU5MN4tbOU4nUAZRTTVbV4HE/sheets/01-v1.csv:151-153`, `downloads/gsheet/q4-2024-complete-q1-2025-forward-test-subscribers__1KgztI4jSp_64GbN_EPsuarWHVyRu5X93sdRsAtwhO1I/sheets/01-q4-forward-test-csv.csv:1-9`, `content/ats-research/2024-12-31-the-last-mudder-report-of-2024/index.md:46-50`, `content/ats-research/2024-12-31-the-last-mudder-report-of-2024/index.md:68-69`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Strategies/AutoStrategy67.cs:29-54`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Strategies/AutoStrategy67.cs:56-67`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Indicators/@Range.cs:27-34`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Indicators/@Range.cs:47-51`, `content/newsletter/2023-11-16-automated-trading-strategy-75-development/index.md:85-98`, `content/the-mudder-report/2021-11-14-the-mudder-report-weekly-update-1172021/index.md:73`.

**Files.** [`AutoStrategy67.cs`](../../downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Strategies/AutoStrategy67.cs), [`@Range.cs`](../../downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Indicators/@Range.cs).

**The author's published back-tests and sheets.**

73 rows of the author's own result sheets and posts name this class (45 forward test, 28 backtest), in 16 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 2 minute | 2024-01-01 to 2024-03-22 | $5,165 | 3.21 | -$4,710 | 4 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 44; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 44, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 44 |
| backtest | NQ | 3 minute | 2024-01-01 to 2024-03-22 | $3,310 | 3.18 | -$3,350 | 4 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 45; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 45, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 45 |
| backtest | NQ | 1 minute | 2024-01-01 to 2024-03-22 | $2,945 | 3.26 | -$1,305 | 2 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 43; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 43, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 43 |
| backtest | MNQ | 2 minute | 2024-01-01 to 2024-03-22 | $516 | 3.21 | -$153 | 4 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 47; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 47, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 47 |
| backtest | MNQ | 3 minute | 2024-01-01 to 2024-03-22 | $328 | 3.17 | -$120 | 4 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 48; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 48, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 48 |
| backtest | MNQ | 1 minute | 2024-01-01 to 2024-03-22 | $294 | 3.28 | -$129 | 2 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 46; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 46, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 46 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 38).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 52 | 2019-01-01 to 2026-11-13 | 1,271 | $22,365 | 0.07 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 12-minute bars; no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `ParabolicStopFraction=0.005`, `RangeThresholdPoints=148.000000000026`, `CrossLookbackBars=1`.
- **To know before running it:** The author's general backtest method uses High tick-based fills. The Q4 forward-test rows give no fill-resolution setting. This historical study uses High resolution with one-minute fills.
- **State:** installed; the trade-list comparison with the author's class is queued.

### `AutoStrategy72`

*Version:* the author's release.

AutoStrategy72 buys when a previous bar's Fisher Transform is below a fixed negative threshold. A percentage profit target and stop loss bracket each long entry.

- **Entry rule:** On each eligible primary bar update, the strategy tests FisherTransform(9)[1].ApproxCompare(-4.16) < 0 and calls EnterLong() at market whenever the comparison is strictly negative. An equal or approximately equal reading does not qualify. The source leaves Calculate at its platform default of OnBarClose.
- **Exits:** State.Configure sets SetProfitTarget(CalculationMode.Percent, 0.01) and SetStopLoss(CalculationMode.Percent, 0.0075). On a long entry execution, NinjaTrader submits a sell-limit target 1% above the entry price and a sell stop-market order 0.75% below it. Session-close handling uses the platform default. The source specifies no signal-based exit.
- **Filters and limits:** The method returns while CurrentBars[0] < BarsRequiredToTrade. There is no explicit position check, clock window, weekday filter or daily profit/loss limit. IncludeTradeHistoryInBacktest=false, IsInstantiatedOnEachOptimizationIteration=true, MaximumBarsLookBack=MaximumBarsLookBack.TwoHundredFiftySix and SupportsOptimizationGraph=false.
- **Size:** EnterLong() uses the platform's strategy order quantity. The source supplies no size argument or sizing rule.
- **Documented set-up:** The July 2023 release tested July 1, 2022 through July 1, 2023 on a custom instrument list, including NQ and MNQ at 7 minutes, ES at 54 and MES at 39. The Q3 2023 table tested NQ 11-minute and EMD 13-minute bars from September 8, 2022 through September 8, 2023. The Q1 2024 sheet again lists NQ 11-minute bars for December 22, 2022 through December 22, 2023, with no parameter overrides or intraday session window specified. The forward-test sheet through May 24, 2024 gives instruments and contracts without bar intervals or session hours. The author says bar frequency and parameters can change each quarter and directs readers to the quarterly reports.
- **Needs:** Uses NinjaTrader's FisherTransform and floating-point ApproxCompare. The class adds two chart plots, with periods 9 and 10, and uses only the 9-period reading for orders. It adds no secondary data series or tick-data input.
- **Limits:** The strict comparison applies to the return value of ApproxCompare. Its tolerance comes from NinjaTrader. A qualifying reading can recur on consecutive bars, and managed entry handling determines whether another order is accepted.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-70.md:20-29`, `strategies/strategy-70.md:42-48`, `content/strategy-descriptions/2023-07-28-automated-trading-strategy-70/index.md:1-5`, `content/strategy-descriptions/2023-07-28-automated-trading-strategy-70/index.md:252-256`, `content/strategy-descriptions/2023-07-28-automated-trading-strategy-70/index.md:280-284`, `data/manifests/images.json:17921-17929`, `data/ocr/72c0d98b799e9d86ed2d881662678d1c25228e27d5fc3faecb84c832413b4ed2.txt:1-11`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:1-6`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:115-116`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:1-3`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:62`, `content/newsletter/2023-11-16-automated-trading-strategy-75-development/index.md:69-79`, `content/newsletter/2023-11-16-automated-trading-strategy-75-development/index.md:102-112`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Strategies/AutoStrategy72.cs:17-25`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Strategies/AutoStrategy72.cs:29-55`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Strategies/AutoStrategy72.cs:58-69`, `content/ats-research/2024-05-28-mudder-report-ats-forward-test-update/index.md:75-81`, `downloads/gsheet/24-subscribers__1TH6zsM8gpFaLhxUAWUFaCy6ubFN-PXKNahNa0K8ItDY/sheets/01-sheet1.csv:1-1`, `downloads/gsheet/24-subscribers__1TH6zsM8gpFaLhxUAWUFaCy6ubFN-PXKNahNa0K8ItDY/sheets/01-sheet1.csv:381-390`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-66`.

**Files.** [`AutoStrategy72.cs`](../../downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Strategies/AutoStrategy72.cs).

**The author's published back-tests and sheets.**

29 rows of the author's own result sheets and posts name this class (23 forward test, 6 backtest), in 9 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 11 minute | 2022-12-22 to 2023-12-22 | $24,555 | 2.51 | -$6,990 | 32 | `downloads/gsheet/ats-q1-2024-backtest-public__1cWD4kultA2fHq3V27b2VE4LvYNYl9hhFeBLtjxoAJSM/ATS Q1 2024 Backtest (Public).xlsx`, sheet "Sheet1", row 62; the same result in `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 62 |
| backtest | NQ | 11 minute | 2022-09-08 to 2023-09-08 | $21,800 | 2.37 | -$3,600 | 30 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart-public-version__1KU_Q5AUl2omeytIEuGFYO5wjzdIPg24u/ATS Mudder Report, Q3 Backtest Performance Chart_Public Version.pdf`; the same result in `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | EMD | 13 minute | 2022-09-08 to 2023-09-08 | $18,730 | 3.86 | -$2,790 | 22 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| forward test | NQ |  |  | $5,325 |  |  |  | `downloads/gsheet/mudder-report-11-27__1jSWk3LdPbtzOQM_hr3x1JfAoBvSg23i8KQJg7LwKpQ8/Mudder Report 11_27.xlsx`, sheet "Copy of Copy of Pivot Table 1", row 179 |
| forward test | MES |  |  | $2,188 |  |  |  | `downloads/gsheet/mudder-report-11-27__1jSWk3LdPbtzOQM_hr3x1JfAoBvSg23i8KQJg7LwKpQ8/Mudder Report 11_27.xlsx`, sheet "Copy of Copy of Pivot Table 1", row 177 |
| forward test | YM |  |  | $1,180 |  |  |  | `downloads/gsheet/mudder-report-11-27__1jSWk3LdPbtzOQM_hr3x1JfAoBvSg23i8KQJg7LwKpQ8/Mudder Report 11_27.xlsx`, sheet "Copy of Copy of Pivot Table 1", row 181 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 21).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 52 | 2019-01-01 to 2026-11-13 | 61 | $8,685 | 0.14 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 11-minute bars; no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `ProfitTargetFraction=0.01`, `StopLossFraction=0.0075`, `FisherPeriod=9`, `FisherThreshold=-4.16`, `FisherBarsAgo=1`.
- **To know before running it:** Author's general fill guidance specifies High tick-based fills. The study uses High one-minute fills.
- **State:** installed; the trade-list comparison with the author's class is queued.

### `AutoStrategy33`

*Version:* the author's release.

The strategy counts the percentage of bars in its ten-bar window that closed above their own opens. An upward crossing triggers a long entry, a low current reading triggers a short entry, and a percentage-based parabolic stop protects positions.

- **Entry rule:** After the primary series reaches BarsRequiredToTrade, each OnBarUpdate first checks CrossAbove(PsychologicalLine(10), 21.600000000076, 1). A cross above that level in the last bar submits an EnterLong() market order. A separate check then submits an EnterShort() market order whenever the current PsychologicalLine(10)[0] compares strictly below 17.100000000081 under ApproxCompare. A short signal can persist across successive updates. The class inherits its calculation timing.
- **Exits:** In State.Configure, SetParabolicStop(CalculationMode.Percent, 0.0175) sets the initial stop distance to 1.75% of entry price and uses NinjaTrader’s managed parabolic stop. An accepted opposite entry can reverse the position. The source defines no profit target or explicit time exit and leaves session-close handling to NinjaTrader.
- **Filters and limits:** CurrentBars[0] must be greater than or equal to BarsRequiredToTrade. The source sets MaximumBarsLookBack=MaximumBarsLookBack.TwoHundredFiftySix. It has no explicit time window, weekday filter, position check or daily P&L limit.
- **Size:** EnterLong() and EnterShort() omit the quantity and use the platform order quantity. The source defines no sizing formula or scale-in schedule.
- **Documented set-up:** The release tested July 1, 2022 through July 1, 2023 on a custom instrument list. Its minute bars were ES 48, HG 10, M2K 35, MES 53, MHG 6, MNQ 52, MYM 53, NQ 52, RTY 59 and YM 53. For September 8, 2022 through September 8, 2023 the Q3 report lists NQ 41 and NKD 56 minutes. For December 22, 2022 through December 22, 2023 the Q1 2024 sheet lists NQ 66 minutes and leaves the parameter column blank. The source has no user-defined settings or intraday window. The May 2024 update and the June 21, 2024 forward-test table give no NQ bar period for AI2.
- **Needs:** PsychologicalLine(10) supplies the signal. The strategy adds both PsychologicalLine(10) and Range() to the chart. Range() plots the high minus the low and has no role in orders. Both are NinjaTrader indicators with source included in the release. The strategy uses only its primary series and requests no tick series.
- **Limits:** The source leaves Calculate, BarsRequiredToTrade, session-close behavior and entry handling at platform defaults. It sets IncludeTradeHistoryInBacktest=false, IsInstantiatedOnEachOptimizationIteration=true and SupportsOptimizationGraph=false. The author recommends High tick-based fills and describes one-tick backtests. The Q1 portfolio row gives no fill resolution.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-70.md:16-29`, `strategies/strategy-70.md:38-43`, `content/strategy-descriptions/2023-07-28-automated-trading-strategy-70/index.md:2-5`, `content/strategy-descriptions/2023-07-28-automated-trading-strategy-70/index.md:252-262`, `content/strategy-descriptions/2023-07-28-automated-trading-strategy-70/index.md:284`, `data/ocr/0532d46f884580eb6ead1ccb66924aef5f154b542f340ce5f85a807c7e338fd7.txt:1-11`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:2`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:107-108`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:2-3`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:54`, `content/ats-research/2024-05-28-mudder-report-ats-forward-test-update/index.md:2-5`, `content/ats-research/2024-05-28-mudder-report-ats-forward-test-update/index.md:106`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Strategies/AutoStrategy33.cs:29-54`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Strategies/AutoStrategy33.cs:57-71`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Indicators/@PsychologicalLine.cs:50-64`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Indicators/@Range.cs:27-34`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Indicators/@Range.cs:48-51`, `content/the-mudder-report/2021-11-14-the-mudder-report-weekly-update-1172021/index.md:73`, `downloads/gsheet/24-subscribers__1TH6zsM8gpFaLhxUAWUFaCy6ubFN-PXKNahNa0K8ItDY/sheets/01-sheet1.csv:1-1`, `downloads/gsheet/24-subscribers__1TH6zsM8gpFaLhxUAWUFaCy6ubFN-PXKNahNa0K8ItDY/sheets/01-sheet1.csv:332-338`, `content/the-mudder-report/2024-06-23-mudder-report-q2-2024-ats-forward/index.md:51-55`, `downloads/gslides/the-mudder-report-6-21-24__1xNJFTugra_IHrwE122_hUI6u3ohJT8z3hBEN89bSPHE/THe Mudder Report 6_21_24.txt:75-75`, `content/the-mudder-report/2023-09-10-the-mudder-report-30-weeks-1-30/index.md:38-46`.

**Files.** [`AutoStrategy33.cs`](../../downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Strategies/AutoStrategy33.cs), [`@PsychologicalLine.cs`](../../downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Indicators/@PsychologicalLine.cs), [`@Range.cs`](../../downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Indicators/@Range.cs).

**The author's published back-tests and sheets.**

22 rows of the author's own result sheets and posts name this class (16 forward test, 6 backtest), in 9 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 66 minute | 2022-12-22 to 2023-12-22 | $45,390 | 2.18 | -$7,725 | 72 | `downloads/gsheet/ats-q1-2024-backtest-public__1cWD4kultA2fHq3V27b2VE4LvYNYl9hhFeBLtjxoAJSM/ATS Q1 2024 Backtest (Public).xlsx`, sheet "Sheet1", row 54; the same result in `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 54 |
| backtest | NQ | 41 minute | 2022-09-08 to 2023-09-08 | $52,575 | 1.98 | -$9,330 | 89 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart-public-version__1KU_Q5AUl2omeytIEuGFYO5wjzdIPg24u/ATS Mudder Report, Q3 Backtest Performance Chart_Public Version.pdf`; the same result in `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | NKD | 56 minute | 2022-09-08 to 2023-09-08 | $5,425 | 3.03 | -$1,375 | 25 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| forward test | NQ |  |  | $5,630 |  |  |  | `downloads/gsheet/mudder-report-11-27__1jSWk3LdPbtzOQM_hr3x1JfAoBvSg23i8KQJg7LwKpQ8/Mudder Report 11_27.xlsx`, sheet "Copy of Copy of Pivot Table 1", row 42 |
| forward test | NQ |  |  | $2,515 |  |  | 3 | `downloads/gslides/the-mudder-report-6-21-24__1xNJFTugra_IHrwE122_hUI6u3ohJT8z3hBEN89bSPHE/THe Mudder Report 6_21_24.pdf` |
| forward test | MNQ |  |  | -$4,978 |  |  |  | `downloads/gsheet/mudder-report-11-27__1jSWk3LdPbtzOQM_hr3x1JfAoBvSg23i8KQJg7LwKpQ8/Mudder Report 11_27.xlsx`, sheet "Copy of Copy of Pivot Table 1", row 39 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 13).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 52 | 2019-01-01 to 2026-11-13 | 697 | $20,900 | 0.09 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 66-minute bars; no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `ParabolicStopFraction=0.0175`, `PsychologicalLinePeriod=10`, `LongCrossLevel=21.600000000076`, `CrossLookbackBars=1`, `ShortLevel=17.100000000081`.
- **To know before running it:** The author recommends High tick-based fills and describes one-tick backtests. The Q1 sheet does not specify the AI2 fill interval. The study uses High resolution with one-minute fills.
- **State:** installed; the trade-list comparison with the author's class is queued.

### `AutoStrategy47`

*Version:* the author's release.

This long-only strategy buys when the current on-balance volume (OBV) is at or below either of two fixed levels. It configures a percentage profit target and a percentage trailing stop.

- **Entry rule:** On each OnBarUpdate call, once CurrentBars[0] is at least BarsRequiredToTrade, the class reads OBV()[0]. If ApproxCompare(81000) or ApproxCompare(606200) returns zero or less, it calls EnterLong() to submit a managed market entry. It tests the level on every eligible update, with no crossing or flat-position test. Calculate and execution timing are inherited from NinjaTrader.
- **Exits:** During State.Configure, SetProfitTarget(CalculationMode.Percent, 0.0475) configures a 4.75% profit-target limit order and SetTrailStop(CalculationMode.Percent, 0.03) configures a 3% trailing stop-market order for the managed entry. The class supplies no other exit call and leaves session-close handling at the platform setting.
- **Filters and limits:** BarsRequiredToTrade gates the primary series. The source adds no time, weekday, position, daily profit or loss filter. The class assigns IncludeTradeHistoryInBacktest=false, IsInstantiatedOnEachOptimizationIteration=true, MaximumBarsLookBack=MaximumBarsLookBack.TwoHundredFiftySix and SupportsOptimizationGraph=false.
- **Size:** EnterLong() uses the platform order quantity. The source supplies no quantity argument or position-sizing formula. In the Q3 2024 forward test, each accepted signal added one contract and up to five long entries could be open at once.
- **Documented set-up:** The July 2023 release describes minute bars on a custom list of instruments for July 1, 2022 through July 1, 2023. The release table gives NQ 18, ES 21, MNQ 48 and MES 58 minutes. The Q1 2024 sheet lists NQ at 79, 77 and 90 minutes. The Q2 sheet gives NQ and MNQ at 47, 61 and 64 minutes. The Q3 2024 forward table lists NQ 09-24 at 79 and 90 minutes, and MNQ 09-24 at 72, 10 and 87 minutes. The forward table leaves the parameters blank, and the class defines no configurable signal, exit or session window.
- **Needs:** The strategy charts and reads the built-in NinjaTrader OBV on the primary series. It adds no data series or tick-data request. The release bundles a copy of the native OBV indicator.
- **Limits:** At the source thresholds, the 606200 comparison includes every OBV level admitted by the 81000 comparison. OBV starts at zero on its first bar, then accumulates signed volume, so the amount of preceding history can affect the signal.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2023-07-28-automated-trading-strategy-70/index.md:2-5`, `content/strategy-descriptions/2023-07-28-automated-trading-strategy-70/index.md:246-254`, `content/strategy-descriptions/2023-07-28-automated-trading-strategy-70/index.md:264-266`, `content/strategy-descriptions/2023-07-28-automated-trading-strategy-70/index.md:284-286`, `strategies/strategy-70.md:24-29`, `strategies/strategy-70.md:42-45`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Strategies/AutoStrategy47.cs:28-55`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Strategies/AutoStrategy47.cs:57-69`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Indicators/@OBV.cs:59-75`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:55-57`, `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/sheets/01-3-m.csv:36-41`, `downloads/gsheet/ats-q3-2024-forward-test__1dCqpeiRSG014QdWqWfdqU5MN4tbOU4nUAZRTTVbV4HE/sheets/01-v1.csv:154-158`, `data/manifests/images.json:17190-17197`, `data/ocr/1ac093e6a98f7b2a8b36eaf4202fa91e8793ff9a14d15782f0b7d93676432924.txt:2-9`, `content/the-mudder-report/2024-06-30-q3-2024-ats-forward-test-portfolio/index.md:63-65`, `content/the-mudder-report/2024-07-15-mudder-report-live-test-strategies/index.md:95-97`, `content/ats-research/2024-09-15-2024-q4-forward-test-update/index.md:2-5`, `content/ats-research/2024-09-15-2024-q4-forward-test-update/index.md:218-220`, `content/ats-research/2024-07-26-the-future-of-automated-trading-is/index.md:186-196`, `forwardtest/README.md:5-11`, `forwardtest/book.csv:1-1`, `forwardtest/book.csv:27-27`, `forwardtest/book.csv:240-240`.

**Files.** [`AutoStrategy47.cs`](../../downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Strategies/AutoStrategy47.cs).

**The author's published back-tests and sheets.**

41 rows of the author's own result sheets and posts name this class (24 backtest, 17 forward test), in 10 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 47 minute | 2024-01-01 to 2024-03-22 | $22,215 | 3.86 | -$5,495 | 16 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 37; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 37, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 37 |
| backtest | NQ | 64 minute | 2024-01-01 to 2024-03-22 | $17,400 | 3.19 | -$5,435 | 16 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 39; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 39, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 39 |
| backtest | NQ | 61 minute | 2024-01-01 to 2024-03-22 | $14,375 | 3.34 | -$5,470 | 10 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 38; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 38, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 38 |
| backtest | MNQ | 47 minute | 2024-01-01 to 2024-03-22 | $2,504 | 5.14 | -$552 | 15 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 40; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 40, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 40 |
| backtest | MNQ | 64 minute | 2024-01-01 to 2024-03-22 | $2,225 | 3.41 | -$545 | 18 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 41; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 41, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 41 |
| backtest | MNQ | 61 minute | 2024-01-01 to 2024-03-22 | $1,673 | 3.36 | -$549 | 12 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 42; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 42, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 42 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 27).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 52 | 2019-01-01 to 2026-11-13 | 5 | $4,850 | 0.30 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 79-minute bars; no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `ProfitTargetFraction=0.0475`, `TrailStopFraction=0.03`, `FirstObvThreshold=81000`, `SecondObvThreshold=606200`.
- **To know before running it:** The author generally recommended High tick-based historical fills. The class-specific fill interval is unpublished. The study uses High one-minute fills. Q3 2024 allowed five concurrent long entries of one contract each.
- **State:** installed; the trade-list comparison with the author's class is queued.

### `AutoStrategy55`

*Version:* the author's release.

AutoStrategy55 buys a low DoubleStochastics reading during a 90-minute window near the start of selected sessions. It evaluates a separate comparison of two OrderFlowMarketDepthMap outputs as its long exit.

- **Entry rule:** On each eligible OnBarUpdate, the class calls EnterLong() for a market entry if DoubleStochastics(9)[0].ApproxCompare(24.000000000076) is at or below zero. The primary bar's timestamp must be strictly later than ActualSessionBegin plus 30 minutes and at or before ActualSessionBegin plus 120 minutes. The timestamp's calendar weekday must be Monday, Tuesday or Wednesday. The reading can qualify on successive bars without crossing the threshold. The class inherits the platform's Calculate mode.
- **Exits:** After evaluating entry, the class independently calls ExitLong() for a market exit if the first map's Values[1][0] is strictly greater under ApproxCompare than the second map's default output at [0]. This check runs outside the entry window and on other weekdays too. The source has no explicit stop, profit target or end-of-window liquidation and inherits the platform's session-close behavior.
- **Filters and limits:** The strategy waits until CurrentBars[0] is at least BarsRequiredToTrade. On initialization of the session iterator or the first bar of a session it obtains the session for Times[0][0] and recalculates the window. It checks the calendar weekday of that bar. The source explicitly sets IncludeTradeHistoryInBacktest=false, IsInstantiatedOnEachOptimizationIteration=true, MaximumBarsLookBack=MaximumBarsLookBack.TwoHundredFiftySix and SupportsOptimizationGraph=false.
- **Size:** EnterLong() and ExitLong() omit quantity. The entry uses the strategy's default quantity. The source does not assign a numeric default quantity. The source provides no sizing input, scaling rule or partial exit.
- **Documented set-up:** For July 1, 2022 through July 1, 2023, the release table lists minute bars for the September 2023 contracts. The periods were ES 31, HG 44, M2K 32, MES 51, MNQ 40, MYM 30, NQ 43, RTY 32 and YM 29. The MHG period is unclear in the archived text of the release table. The Q3 portfolio table covering September 8, 2022 through September 8, 2023 lists HG and MHG at 54 minutes. The Q1 2024 subscriber table covering December 22, 2022 through December 22, 2023 gives NQ at 55 minutes with an empty parameters cell. The class declares no user inputs. The entry window and weekdays are set in code.
- **Needs:** Uses NinjaTrader DoubleStochastics, OrderFlowMarketDepthMap and SessionIterator on the primary series. It registers two stochastics with periods 9 and 10. Both depth maps use BaseVolumeRange.Percent, 80, 20, OpacityDistribution.Normal and trailing true and false options. The remaining integer is 100 on the first map and 99 on the second. The source adds no data series or explicit trade-tick series. It relies on the platform to supply the depth-map outputs.
- **Limits:** The plotted period-10 stochastic is never read by the orders. The strategy directly indexes the first depth map's second output and gives no fallback if that output is unavailable. The source does not say how the platform supplies historical depth for that comparison or identify the plots by name.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2023-07-28-automated-trading-strategy-70/index.md:2-5`, `content/strategy-descriptions/2023-07-28-automated-trading-strategy-70/index.md:252-254`, `content/strategy-descriptions/2023-07-28-automated-trading-strategy-70/index.md:268-270`, `data/manifests/images.json:11198-11206`, `data/ocr/6794f3a5abbb5868e2389282e292b3dbc7a15594993813d0c86a0ac47f2db1ec.txt:1-11`, `content/strategy-descriptions/2023-07-28-automated-trading-strategy-70/index.md:284-296`, `strategies/strategy-70.md:16-25`, `strategies/strategy-70.md:42-48`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Strategies/AutoStrategy55.cs:28-48`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Strategies/AutoStrategy55.cs:49-59`, `downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Strategies/AutoStrategy55.cs:61-88`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:1-3`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:109-110`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:1-4`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:58`, `content/ats-research/2024-05-28-mudder-report-ats-forward-test-update/index.md:75-81`, `downloads/gsheet/24-subscribers__1TH6zsM8gpFaLhxUAWUFaCy6ubFN-PXKNahNa0K8ItDY/sheets/01-sheet1.csv:362-368`, `forwardtest/README.md:9-14`, `forwardtest/book.csv:1-257`.

**Files.** [`AutoStrategy55.cs`](../../downloads/gdrive/ai-generate__16By1oDnCeBWdC7nAGSi5pOA9I2awW_AQ/src/Strategies/AutoStrategy55.cs).

**The author's published back-tests and sheets.**

23 rows of the author's own result sheets and posts name this class (17 forward test, 6 backtest), in 9 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 55 minute | 2022-12-22 to 2023-12-22 | $33,795 | 1.65 | -$10,115 | 52 | `downloads/gsheet/ats-q1-2024-backtest-public__1cWD4kultA2fHq3V27b2VE4LvYNYl9hhFeBLtjxoAJSM/ATS Q1 2024 Backtest (Public).xlsx`, sheet "Sheet1", row 58; the same result in `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 58 |
| backtest | HG | 54 minute | 2022-09-08 to 2023-09-08 | $20,237 | 1.86 | -$7,173 | 62 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart-public-version__1KU_Q5AUl2omeytIEuGFYO5wjzdIPg24u/ATS Mudder Report, Q3 Backtest Performance Chart_Public Version.pdf`; the same result in `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | MHG | 54 minute | 2022-09-08 to 2023-09-08 | $2,431 | 2.41 | -$673 | 55 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| forward test | NQ |  |  | $3,225 |  |  | 1 | `downloads/gslides/the-mudder-report-6-21-24__1xNJFTugra_IHrwE122_hUI6u3ohJT8z3hBEN89bSPHE/THe Mudder Report 6_21_24.pdf` |
| forward test | HG |  |  | -$1,100 |  |  |  | `downloads/gsheet/mudder-report-11-27__1jSWk3LdPbtzOQM_hr3x1JfAoBvSg23i8KQJg7LwKpQ8/Mudder Report 11_27.xlsx`, sheet "Copy of Copy of Pivot Table 1", row 59 |
| forward test | MHG |  |  | -$1,442 |  |  |  | `downloads/gsheet/mudder-report-11-27__1jSWk3LdPbtzOQM_hr3x1JfAoBvSg23i8KQJg7LwKpQ8/Mudder Report 11_27.xlsx`, sheet "Copy of Copy of Pivot Table 1", row 61 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 15).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 52 | 2019-01-01 to 2026-11-13 |  |  |  | no_trades |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 55-minute bars; no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `EntryDelayMinutes=30`, `EntryWindowMinutes=90`, `MapUpperVolumePercent=80`, `MapLowerVolumePercent=20`, `FirstDepthMapSetting=100`, `SecondDepthMapSetting=99`, `StochasticPeriod=9`, `StochasticEntryThreshold=24.000000000076`.
- **To know before running it:** Reference run aborted on bar 21: out-of-range index in previous NQ 55, NQ 52 and copper 54 backtests. The precise expression is unconfirmed. Requires NinjaTrader OrderFlowMarketDepthMap: confirm the referenced depth-map outputs and historical market-depth availability. Trade ticks alone do not reconstruct the order book. Author recommends High tick-based fills. The study uses High one-minute fills. The queue serializes StochasticEntryThreshold=24.000000000076 as 24.0000000001 in the parity job and rounds the grid values too. Exact threshold reproduction requires full-precision queue formatting.
- **State:** installed; the trade-list comparison with the author's class is queued.
