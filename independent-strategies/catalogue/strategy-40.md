# Strategy 40: the author's open-source classes

Written 2026-11-30 15:13 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-40.md`](../../strategies/strategy-40.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 40 | NQ | Core | live | 50 | 235 | 52.8 | 1.13 | $22,115 | $442 | -$32,780 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 30). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy40`

*Version:* the author's release.

Strategy 40 buys a downward MACD crossover when the signal line is above its upper threshold and sells short an upward crossover when the signal line is below its lower threshold. A cross of the MACD line through a separate level exits each side.

- **Entry rule:** At each primary bar close, calculate MACD(Close, 12, 26, 9). If the current signal line MACD1.Avg[0] is strictly below MACDMinimum and the MACD line crosses above that signal line within one bar, submit a short market order. If MACD1.Avg[0] is strictly above MACDMaximum and the MACD line crosses below the signal line within one bar, submit a long market order. The defaults are MACDMaximum=12 and MACDMinimum=-18.
- **Exits:** On the primary bar close, submit ExitShort when the MACD line crosses below ShortMACDexit and ExitLong when it crosses above LongMACDexit. Both checks use a one-bar lookback and submit market orders. The defaults are LongMACDexit=2, ShortMACDexit=-2 and IsExitOnSessionCloseStrategy=false. The four independent checks run in the order short entry, short exit, long entry and long exit. The source defines no price stop or profit target.
- **Filters and limits:** Calculate=Calculate.OnBarClose, EntriesPerDirection=1 and BarsRequiredToTrade=20. The update returns when BarsInProgress != 0 or CurrentBars[0] < 1. There are no weekday, clock or P&L filters.
- **Size:** Every entry and exit passes Convert.ToInt32(DefaultQuantity). The platform supplies the quantity. The class has no separate quantity input or sizing formula.
- **Documented set-up:** The January 2022 source specifies NQ 36-range bars with MACDMaximum=12, MACDMinimum=-18, LongMACDexit=2 and ShortMACDexit=-2, High order-fill resolution and session-close exit disabled. The master sheet ending December 1, 2022 gives ES 10-minute bars with those thresholds and a 17:00 Eastern (16:00 Central) autoclose. The August 2, 2023 update lists ES 13-minute bars and SI 1-minute bars. The Q3 2023 sheet lists ES and MES 14-minute bars with the original four thresholds. The Q1 2024 sheet covers December 22, 2022 through December 22, 2023 and lists three NQ 84-minute variants. In the same parameter order they are 42/-44/39/1, 42/-44/40/-2 and 42/-43/20/1. Those rows specify no clock window.
- **Needs:** The source uses NinjaTrader's MACD on the primary Close and adds no data series. It requests OrderFillResolution=OrderFillResolution.High, OrderFillResolutionType=BarsPeriodType.Tick and OrderFillResolutionValue=1 for historical fills.
- **Limits:** The original MACD crossover directions are intentional. The August 2024 retrospective describes the original rule and a later strategy that reverses it. The archived NQ forward-test listing does not identify the source class or parameter values used.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `downloads/gdrive/copy-of-strategy-40__1j398ojmet40_vRM0BMsdgHSTKYjTItO0/src/Strategies/Strategy40.cs:26-72`, `downloads/gdrive/copy-of-strategy-40__1j398ojmet40_vRM0BMsdgHSTKYjTItO0/src/Strategies/Strategy40.cs:76-108`, `downloads/gdrive/copy-of-strategy-40__1j398ojmet40_vRM0BMsdgHSTKYjTItO0/src/Strategies/Strategy40.cs:112-135`, `content/strategy-descriptions/2022-01-04-automated-trading-strategy-40/index.md:103-129`, `strategies/strategy-40.md:24-41`, `strategies/strategy-40.md:43-49`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:72-73`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:2-3`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:34-36`, `content/newsletter/2024-08-08-is-this-the-one/index.md:93-119`, `content/newsletter/2024-08-08-is-this-the-one/index.md:127-169`, `downloads/gdrive/copy-of-strategy-40__1j398ojmet40_vRM0BMsdgHSTKYjTItO0/src/Indicators/@MACD.cs:77-100`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:1-1`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:73-73`, `content/the-mudder-report/2023-08-02-the-mudder-report-30-7923-72823-week/index.md:165-168`.

**Files.** [`Strategy40.cs`](../../downloads/gdrive/copy-of-strategy-40__1j398ojmet40_vRM0BMsdgHSTKYjTItO0/src/Strategies/Strategy40.cs), [`@MACD.cs`](../../downloads/gdrive/copy-of-strategy-40__1j398ojmet40_vRM0BMsdgHSTKYjTItO0/src/Indicators/@MACD.cs).

**The author's published back-tests and sheets.**

37 rows of the author's own result sheets and posts name this class (22 forward test, 15 backtest), in 15 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 84 minute | 2022-12-22 to 2023-12-22 | $69,225 | 5.65 | -$11,230 | 13 | `downloads/gsheet/ats-q1-2024-backtest-public__1cWD4kultA2fHq3V27b2VE4LvYNYl9hhFeBLtjxoAJSM/ATS Q1 2024 Backtest (Public).xlsx`, sheet "Sheet1", row 34; the same result in `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 34 |
| backtest | ES | 14 minute | 2022-09-08 to 2023-09-08 | $22,012 | 9.89 | -$2,162 | 23 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart-public-version__1KU_Q5AUl2omeytIEuGFYO5wjzdIPg24u/ATS Mudder Report, Q3 Backtest Performance Chart_Public Version.pdf`; the same result in `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | MES | 14 minute | 2022-09-08 to 2023-09-08 | $2,174 | 9.59 | -$215 | 23 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | ES | 13 minute | 2022-07-01 to 2023-07-01 | $30,013 | 8.00 | -$2,625 | 29 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | SI | 1 minute | 2022-07-01 to 2023-07-01 | $19,775 | 7.76 | -$1,625 | 23 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | ES | 10 minute | 2021-12-01 to 2022-12-01 | $27,912 | 1.81 | -$13,700 | 56 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:73` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 22).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 84 | 2019-01-01 to 2026-11-13 | 91 | $9,900 | 0.04 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): ES 10-minute bars; `MACDMaximum=12`, `MACDMinimum=-18`, `LongMACDexit=2`, `ShortMACDexit=-2`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSignalPeriod=9`, `EntryCrossLookback=1`, `ExitCrossLookback=1`.
- **To know before running it:** Needs tick data: reproducing the source's High/1-tick fill setting requires Last ticks. The entries and exits evaluate primary minute-bar closes. The ranked ES recipe uses the CME US Index Futures ETH session close at 16:00 Central. Apply IsExitOnSessionCloseStrategy=true in the Analyzer.
- **Comparison with the author's class:** 3,178 identical trades on NQ, 10-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study, with `IsExitOnSessionCloseStrategy` True in the Analyzer).
- **State:** search finished; the final comparison runs are queued.

### `Strategy40rev`

*Version:* reversed version.

Strategy 40_rev buys an upward MACD crossover from a low signal-line reading and sells short on a downward crossover from a high reading. Separate MACD levels determine when to close each side.

- **Entry rule:** At each primary bar close, MACD(Close, 12, 26, 9) supplies its main line and its signal line (Avg). A current Avg[0] strictly below MACDMinimum=-18 and a CrossAbove of the main line over Avg in the last bar trigger a market buy. A current Avg[0] strictly above MACDMaximum=12 and a CrossBelow of the main line under Avg in the last bar trigger a market short entry. Neither entry checks the current position.
- **Exits:** A one-bar CrossBelow of the main MACD line through ShortMACDexit=-2 submits ExitLong at market. A one-bar CrossAbove through LongMACDexit=2 submits ExitShort at market. The four conditions run independently in long-entry, long-exit, short-entry, short-exit order. IsExitOnSessionCloseStrategy=false allows positions to carry across sessions. There is no price stop, target or time exit.
- **Filters and limits:** Calculate=Calculate.OnBarClose, BarsRequiredToTrade=20, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. The update returns when BarsInProgress is nonzero or CurrentBars[0] is less than 1. Both directions are active. The code has no clock, weekday or profit-and-loss filter.
- **Size:** Each entry and explicit exit requests Convert.ToInt32(DefaultQuantity). The strategy source leaves the platform’s default quantity in control.
- **Documented set-up:** The August 8, 2024 release describes an 84-minute chart with entry thresholds -43 and 42, a long exit below 20 and a short exit above 1. The Q4 2024 workbook republished on March 20, 2025 lists 46-minute NQ and ES data series with values of 42, -43, 20 and 1 for MACDMaximum, MACDMinimum, LongMACDexit and ShortMACDexit, respectively. With those settings, a downward cross of 1 exits longs and an upward cross of 20 exits shorts. The workbook supplies no intraday trading window.
- **Needs:** NinjaTrader MACD uses the primary close and plots its main line, signal line and histogram. The strategy adds no data series. OrderFillResolution=OrderFillResolution.High, OrderFillResolutionType=BarsPeriodType.Tick and OrderFillResolutionValue=1 request one-tick historical fill data.
- **Limits:** The August release’s opening reverse-rule example uses 12 for the long entry gate, -18 for the short entry gate, 2 for the long exit and -2 for the short exit. The source defaults use -18, 12, -2 and 2 for those roles. The release’s subsequent 84-minute example specifies a long exit below 20 and a short exit above 1. The Q4 workbook assigns 20 to LongMACDexit, which closes shorts, and 1 to ShortMACDexit, which closes longs. Its NQ variation label and quantity-chart label imply 84-minute bars, while the NQ row’s data-series field says 46 minutes.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `downloads/gdrive/strategy40rev__1uEig1P1Cy7EFcRECiv7HZl7jgJx9A6F8/src/Strategies/Strategy40rev.cs:25-61`, `downloads/gdrive/strategy40rev__1uEig1P1Cy7EFcRECiv7HZl7jgJx9A6F8/src/Strategies/Strategy40rev.cs:63-110`, `downloads/gdrive/strategy40rev__1uEig1P1Cy7EFcRECiv7HZl7jgJx9A6F8/src/Strategies/Strategy40rev.cs:112-139`, `downloads/gdrive/strategy40rev__1uEig1P1Cy7EFcRECiv7HZl7jgJx9A6F8/src/Indicators/@MACD.cs:31-58`, `downloads/gdrive/strategy40rev__1uEig1P1Cy7EFcRECiv7HZl7jgJx9A6F8/src/Indicators/@MACD.cs:63-69`, `downloads/gdrive/strategy40rev__1uEig1P1Cy7EFcRECiv7HZl7jgJx9A6F8/src/Indicators/@MACD.cs:77-117`, `content/newsletter/2024-08-08-is-this-the-one/index.md:1-5`, `content/newsletter/2024-08-08-is-this-the-one/index.md:49-63`, `content/newsletter/2024-08-08-is-this-the-one/index.md:129-147`, `content/newsletter/2024-08-08-is-this-the-one/index.md:149-169`, `content/newsletter/2024-08-08-is-this-the-one/index.md:207-211`, `strategies/strategy-40.md:35-49`, `content/the-mudder-report/2025-03-20-q1-2025-forward-test-results-are/index.md:2-4`, `content/the-mudder-report/2025-03-20-q1-2025-forward-test-results-are/index.md:36-36`, `downloads/gsheet/q4-2024-q1-2025-forward-test-week10-subscribers__1YfYEN9xyNyoGt_q1nCLMIIjLYNnOvSCjs8g07spIfC8/sheets/01-q4-forward-test-csv.csv:1-2`, `downloads/gsheet/q4-2024-q1-2025-forward-test-week10-subscribers__1YfYEN9xyNyoGt_q1nCLMIIjLYNnOvSCjs8g07spIfC8/sheets/01-q4-forward-test-csv.csv:27-29`, `downloads/gsheet/q4-2024-q1-2025-forward-test-week10-subscribers__1YfYEN9xyNyoGt_q1nCLMIIjLYNnOvSCjs8g07spIfC8/sheets/02-q4-qty-bar-graph.csv:50-50`.

**Files.** [`Strategy40rev.cs`](../../downloads/gdrive/strategy40rev__1uEig1P1Cy7EFcRECiv7HZl7jgJx9A6F8/src/Strategies/Strategy40rev.cs), [`@MACD.cs`](../../downloads/gdrive/strategy40rev__1uEig1P1Cy7EFcRECiv7HZl7jgJx9A6F8/src/Indicators/@MACD.cs).

**The author's published back-tests and sheets.**

45 rows of the author's own result sheets and posts name this class (45 forward test), in 3 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | MNQ | 84 minute | 2024-09-19 to 2024-12-19 | $934 | 1.64 |  |  | `downloads/gsheet/q4-2024-complete-q1-2025-forward-test-subscribers__1KgztI4jSp_64GbN_EPsuarWHVyRu5X93sdRsAtwhO1I/Q4 2024 (Complete) & Q1 2025 Forward Test (Subscribers).xlsx`, sheet "Q4 Forward Test.csv", row 28 |
| forward test | MNQ | 84 minute | 2024-09-19 to 2024-12-19 | $934 | 1.64 |  |  | `downloads/gsheet/q4-2024-q1-2025-forward-test-week10-subscribers__1YfYEN9xyNyoGt_q1nCLMIIjLYNnOvSCjs8g07spIfC8/Q4 2024 & Q1 2025 Forward Test_week10 (Subscribers).xlsx`, sheet "Q4 Forward Test.csv", row 28 |
| forward test | MNQ | 84 minute | 2024-09-19 to 2024-12-19 | $934 | 1.64 |  |  | `downloads/gsheet/q4-2024-q1-2025-forward-test-week5-subscribers__1RQBAhc73TMhFr7BnHKNAnHHZaU7ZF19nS1rwr6POI24/Q4 2024 & Q1 2025 Forward Test_week5 (Subscribers).xlsx`, sheet "Q4 Forward Test.csv", row 28 |
| forward test | RTY | 12 minute | 2024-09-19 to 2024-12-19 | $0 | 0.00 |  |  | `downloads/gsheet/q4-2024-complete-q1-2025-forward-test-subscribers__1KgztI4jSp_64GbN_EPsuarWHVyRu5X93sdRsAtwhO1I/Q4 2024 (Complete) & Q1 2025 Forward Test (Subscribers).xlsx`, sheet "Q4 Forward Test.csv", row 26 |
| forward test | ES | 46 minute | 2024-09-19 to 2024-12-19 | $0 | 0.00 |  |  | `downloads/gsheet/q4-2024-complete-q1-2025-forward-test-subscribers__1KgztI4jSp_64GbN_EPsuarWHVyRu5X93sdRsAtwhO1I/Q4 2024 (Complete) & Q1 2025 Forward Test (Subscribers).xlsx`, sheet "Q4 Forward Test.csv", row 29 |
| forward test | 6E | 46 minute | 2024-09-19 to 2024-12-19 | $0 | 0.00 |  |  | `downloads/gsheet/q4-2024-complete-q1-2025-forward-test-subscribers__1KgztI4jSp_64GbN_EPsuarWHVyRu5X93sdRsAtwhO1I/Q4 2024 (Complete) & Q1 2025 Forward Test (Subscribers).xlsx`, sheet "Q4 Forward Test.csv", row 30 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 21).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 84 | 2019-01-01 to 2026-11-13 | 91 | -$11,720 | -0.04 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 46-minute bars; `MACDMaximum=42`, `MACDMinimum=-43`, `LongMACDexit=20`, `ShortMACDexit=1`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSignalPeriod=9`, `EntryCrossLookback=1`, `ExitCrossLookback=1`.
- **To know before running it:** Needs tick data: reproducing the source's High/1-tick fill setting requires Last ticks. The entries and exits evaluate primary minute-bar closes.
- **State:** installed; the trade-list comparison with the author's class is queued.
