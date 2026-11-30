# Strategy 5: the author's open-source classes

Written 2026-11-30 16:25 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-5.md`](../../strategies/strategy-5.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 5 Enhanced | NQ | Core | armed | 113 | 123 | 39 | 1.56 | $8,590 | $76 | -$2,240 |
| Strategy 5 A | NQ | Core | armed | 113 | 85 | 32.9 | 0.76 | -$32,220 | -$285 | -$39,150 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, lines 50, 232). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy5`

*Version:* the author's release.

Strategy 5 trades MACD crossovers in either direction when double stochastics of Relative Spread Strength confirms the move. It exits on an opposite MACD crossover or through the native session-close rule.

- **Entry rule:** At each primary bar close, the strategy compares the MACD(Close, 12, 26, 9) default line with its Avg signal line. A CrossAbove within the two-bar lookback submits a long market entry if the current DoubleStochasticsinput(RSS(Close, 10, 40, 5), 10) value is at least DStop=90. A CrossBelow within the same lookback submits a short market entry if the current value is at most Dsbottom=10. The entry conditions run in that order and have no explicit flat-position check.
- **Exits:** After checking the entries, the strategy submits a long market exit on CrossBelow or a short market exit on CrossAbove of the same MACD lines, each with a one-bar lookback. The oscillator applies only to entries. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the native session-close exit. There is no price stop, trailing stop or profit target.
- **Filters and limits:** Calculate=Calculate.OnBarClose, BarsRequiredToTrade=20, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. The update returns immediately for a nonprimary series or when the primary bar index is below 2. The strategy defines no clock window, weekday rule or profit or loss limit.
- **Size:** Each market entry and exit passes Convert.ToInt32(DefaultQuantity) as its quantity. The class defines no separate sizing input or position-size adjustment.
- **Documented set-up:** The release gives MACD fast 12, slow 26 and smoothing 9, and RSS EMA1 10, EMA2 40 and length 5. The 2021–22 sheet uses NQ 36-range bars in both directions and specifies a 17:00 Eastern autoclose (16:00 Central). The December 2021–December 2022 sheet gives YM 23, RTY 27 and EMD 25 minutes with 90/10/14. The April 2022–April 2023 PDF lists FDAX 51-minute bars with no parameter override. Its header specifies a one-tick secondary series. The workbook with the same FDAX row gives a 17:00 Eastern autoclose (16:00 Central). The author's instructions call for High tick fills on single-series strategies. The July 2022–July 2023 portfolio chart also lists RTY 59-minute bars. The source defaults are DStop=90, Dsbottom=10 and Period=14. The Q2 2025 incubator lists those same settings on YM 71, NQ 44, GC 88 and ES 34 minutes. In June 2026 the author also reported testing the original on NQ from April 26 through June 8. The post discusses minute bars without stating a specific period for this run in the text. The July 2026 forward-test table lists Strategy 5 on NQ 44-minute bars with a 21:30 to 01:00 Central window.
- **Needs:** The strategy calls NinjaTrader MACD and RSS on primary closes and passes RSS into the bundled DoubleStochasticsinput indicator. Its custom indicator applies rolling extrema to that input and smooths its two stochastic stages with three-bar EMAs. The strategy adds no secondary series and reads no ticks directly on minute bars.
- **Limits:** The release prose uses strict threshold comparisons. The source includes equality at both thresholds. Period=14 appears among the strategy inputs, but only the literal 10 is passed as the double-stochastics period. The class ties its native exit to the trading-hours session close. Its properties cannot set a fixed 16:00 Central exit or select the 2026 overnight entry window.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2021-01-14-automated-trading-strategy-5/index.md:2-5`, `content/strategy-descriptions/2021-01-14-automated-trading-strategy-5/index.md:59-77`, `content/strategy-descriptions/2021-01-14-automated-trading-strategy-5/index.md:83-87`, `strategies/strategy-5.md:34-43`, `strategies/strategy-5.md:84-91`, `downloads/gdrive/copy-of-strategy-5-nt8__1xDzPqJqZ2y1h91weOUlu9sAd-niWJeUB/src/Strategies/Strategy5.cs:25-70`, `downloads/gdrive/copy-of-strategy-5-nt8__1xDzPqJqZ2y1h91weOUlu9sAd-niWJeUB/src/Strategies/Strategy5.cs:73-107`, `downloads/gdrive/copy-of-strategy-5-nt8__1xDzPqJqZ2y1h91weOUlu9sAd-niWJeUB/src/Strategies/Strategy5.cs:109-130`, `downloads/gdrive/copy-of-strategy-5-nt8__1xDzPqJqZ2y1h91weOUlu9sAd-niWJeUB/src/Indicators/DoubleStochasticsinput.cs:45-69`, `downloads/gdrive/copy-of-strategy-5-nt8__1xDzPqJqZ2y1h91weOUlu9sAd-niWJeUB/src/Indicators/DoubleStochasticsinput.cs:72-95`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:14-14`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:1-1`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:19-21`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:1-4`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:17-17`, `content/the-mudder-report/2021-11-14-the-mudder-report-weekly-update-1172021/index.md:73-73`, `downloads/gsheet/q2-2025-incubator__16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/sheets/01-q2-2025-incubator.csv:10-13`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-5`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:14-14`, `content/strategy-descriptions/2026-06-11-automated-trading-strategies-4-enhanced/index.md:68-86`, `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/sheets/01-sheet30.csv:2-2`, `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/sheets/01-sheet30.csv:18-18`, `content/newsletter/2023-07-18-automated-trading-strategies-q2-2023/index.md:113-113`, `content/strategy-descriptions/2026-06-11-automated-trading-strategies-4-enhanced/index.md:100-102`.

**Files.** [`Strategy5.cs`](../../downloads/gdrive/copy-of-strategy-5-nt8__1xDzPqJqZ2y1h91weOUlu9sAd-niWJeUB/src/Strategies/Strategy5.cs), [`DoubleStochasticsinput.cs`](../../downloads/gdrive/copy-of-strategy-5-nt8__1xDzPqJqZ2y1h91weOUlu9sAd-niWJeUB/src/Indicators/DoubleStochasticsinput.cs). Calls the author's indicator `DoubleStochasticsinput`.

**The author's published back-tests and sheets.**

12 rows of the author's own result sheets and posts name this class (8 backtest, 4 forward test), in 7 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | RTY | 59 minute | 2022-07-01 to 2023-07-01 | $21,855 | 1.41 | -$6,650 | 168 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | FDAX | 51 minute | 2022-04-01 to 2023-04-01 | $38,175 | 1.44 | -$26,300 | 132 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:17`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 18 |
| backtest | EMD | 25 minute | 2021-12-01 to 2022-12-01 | $69,430 | 1.30 | -$25,720 | 389 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:21` |
| backtest | YM | 23 minute | 2021-12-01 to 2022-12-01 | $50,875 | 1.40 | -$14,295 | 416 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:19` |
| backtest | RTY | 27 minute | 2021-12-01 to 2022-12-01 | $34,290 | 1.34 | -$8,830 | 390 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:20` |
| backtest | NQ | 36 range | 2021-03-01 to 2022-03-01 | -$18,215 | 0.98 | -$67,920 | 6,304 | `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:14` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 7).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Range 36 | 2026-08-13 to 2026-11-13 | 5,378 | -$81,990 | -3.58 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): FDAX 51-minute bars; `DStop=90`, `Dsbottom=10`, `Period=14`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSignalPeriod=9`, `RssFastEmaPeriod=10`, `RssSlowEmaPeriod=40`, `RssLength=5`, `DoubleStochasticsPeriod=10`, `EntryCrossLookback=2`, `ExitCrossLookback=1`.
- **To know before running it:** The author's recipe is for FDAX; the study carries it to NQ and ES as the reference there (same bars; distances that depend on the price level are converted). Uses the author's indicator DoubleStochasticsinput. Author used one-tick fills. The study uses High resolution with one-minute fills.
- **Comparison with the author's class:** 1,692 identical trades on NQ, 51-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.

### `Strategy5_A_Enhanced`

*Version:* "Enhanced" build of the author's 2026 forward-test package (v4), deployment A.

Strategy 5 A trades MACD crosses during an overnight window when the double stochastic of Relative Spread Strength confirms the direction. Opposing MACD crosses, the window-end rule and the native session exit can close a position.

- **Entry rule:** At each eligible primary bar close inside the window, CrossAbove(MACD1.Default, MACD1.Avg, 2) tests for an upward cross in the last two bars. If the current DoubleStochasticsinput1[0] is at or above DStop=90 and Direction permits longs, EnterLong submits a market order. CrossBelow with the same two-bar lookback, a current stochastic at or below Dsbottom=10, and a direction permitting shorts submits an EnterShort market order. Both calls use Quantity and an empty signal name. The entry checks run independently in that order and may submit an opposite-side entry while holding.
- **Exits:** Inside the window, after both entry checks, a MACD cross below its average on the current bar calls ExitLong, and a cross above calls ExitShort. These market exits each use a one-bar cross lookback and Quantity, independently of Direction and the stochastic reading. Outside the window, FlattenAtWindowEnd=true submits a market exit for Quantity on each primary close while a position remains, then the method returns. With the switch off, it returns immediately and skips the MACD exits as well. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the native session exit. The strategy sets no stop or profit target.
- **Filters and limits:** Calculate=Calculate.OnBarClose and BarsRequiredToTrade=20. The callback returns on nonprimary updates or when CurrentBars[0] < 2. EnableTimeFilter=true tests ToTime(Time[0]) on the platform clock. A start at or before the end admits timestamps at or above the start and strictly below the end. An overnight window admits timestamps at or above the start or strictly below the end. Equal endpoints admit no bar. Disabling the filter admits every time and bypasses the window exit. Direction=TradeDir.Both enables both entry sides. The other choices are Long and Short.
- **Size:** Quantity=1 supplies each entry and each explicit exit. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries apply to the entry calls.
- **Documented set-up:** The July 2026 Q3/Q4 table specifies long and short on NQ 44-minute bars from 21:30 to 01:00 US Central. The A source sets DStop=90, Dsbottom=10, Period=14, EnableTimeFilter=true, StartTime=213000, EndTime=10000, FlattenAtWindowEnd=true, Quantity=1 and Direction=TradeDir.Both. The code creates MACD(Close, 12, 26, 9), RSS(Close, 10, 40, 5) and DoubleStochasticsinput(RSS1, 10). The January 2021 release also documents the MACD and RSS lengths and refers readers to the latest performance chart for bars.
- **Needs:** MACD and RSS take the primary close as input. The A header lists RSS and DoubleStochasticsinput as dependencies. NinjaTrader supplies RSS, also present in the original Strategy 5 download as @RSS.cs. The Wave 4 package supplies DoubleStochasticsinput.cs, which takes the RSS output. The strategy adds no data series and evaluates on bar close.
- **Limits:** The January 2021 post describes strict stochastic thresholds. The A implementation includes equality at 90 and 10. The original Period=14 property is assigned and exposed but never read. A window end that falls between bar closes is first evaluated on the next bar close. Applying the strategy outside NQ prints an intended-instrument warning and trading continues.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2021-01-14-automated-trading-strategy-5/index.md:2-5`, `content/strategy-descriptions/2021-01-14-automated-trading-strategy-5/index.md:61-77`, `content/strategy-descriptions/2021-01-14-automated-trading-strategy-5/index.md:83-87`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:2-5`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:38-44`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:2-5`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:22-24`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:115-115`, `strategies/strategy-5.md:35-42`, `strategies/strategy-5.md:46-48`, `downloads/gdrive/copy-of-strategy-5-nt8__1xDzPqJqZ2y1h91weOUlu9sAd-niWJeUB/src/Indicators/@RSS.cs:1-3`, `downloads/gdrive/copy-of-strategy-5-nt8__1xDzPqJqZ2y1h91weOUlu9sAd-niWJeUB/src/Indicators/@RSS.cs:28-33`, `strategies/strategy-5.md:75-75`, `forwardtest/book.csv:232-232`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-5`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:14-14`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy5_A_Enhanced.cs:13-26`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy5_A_Enhanced.cs:28-60`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy5_A_Enhanced.cs:62-87`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy5_A_Enhanced.cs:89-106`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy5_A_Enhanced.cs:108-135`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy5_A_Enhanced.cs:138-175`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/DoubleStochasticsinput.cs:48-69`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/DoubleStochasticsinput.cs:72-107`.

**Files.** [`Strategy5_A_Enhanced.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy5_A_Enhanced.cs), [`DoubleStochasticsinput.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/DoubleStochasticsinput.cs). Calls the author's indicator `DoubleStochasticsinput`.

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 forward test), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | NQ | 44 minute | 2026-07-19 to 2026-07-24 | -$35 | 0.96 | $800 | 2 | `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 44 | 2019-01-01 to 2026-11-13 | 411 | -$21,045 | -0.58 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 44-minute bars; `DStop=90`, `Dsbottom=10`, `Period=14`, `EnableTimeFilter=true`, `StartTime=213000`, `EndTime=10000`, `FlattenAtWindowEnd=true`, `Quantity=1`, `Direction=Both`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSignalPeriod=9`, `RssFastEmaPeriod=10`, `RssSlowEmaPeriod=40`, `RssLength=5`, `StochasticPeriod=10`, `EntryCrossLookbackBars=2`, `ExitCrossLookbackBars=1`.
- **To know before running it:** Uses the author's indicator DoubleStochasticsinput. ES, MES and MNQ produce the intended-instrument warning at data load and continue trading. Use a trading-hours template with overnight data and a US Central platform clock. The time filter compares the primary bar timestamp directly.
- **Comparison with the author's class:** 411 identical trades on NQ, 44-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.
