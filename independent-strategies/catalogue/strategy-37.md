# Strategy 37: the author's open-source classes

Written 2026-11-30 17:01 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-37.md`](../../strategies/strategy-37.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 37 | NQ | Observe | live | 4 | 6 | 0 | 0 | -$1,535 | -$384 | -$1,535 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 148). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy37`

*Version:* the author's release.

Strategy 37 follows consecutive directional bars on the primary instrument and uses a run of gold bars as an exit signal. A fixed tick stop and profit target also protect each entry.

- **Entry rule:** On each eligible primary bar close, submit a market long entry when NBarsUp(Close, Barsuplong, true, true, true)[0] equals 1. With Barsuplong=7, each of seven successive bars must close strictly above its predecessor’s close and its own open and have a strictly higher high and low than its predecessor. Independently, submit a market short entry when NBarsDown(Close, Barsdownshort, true, true, true)[0] equals 1. With Barsdownshort=9, each of nine successive bars must close strictly below its predecessor’s close and its own open and have a strictly lower high and low. Each indicator tests the run ending on the current bar, so a continuing run can signal on successive primary closes.
- **Exits:** A filled managed entry in the opposite direction reverses the primary position. After both entry checks on the same primary close, submit a market ExitLong when NBarsUp(Closes[4], BarsupexitGC, true, true, true)[0] equals 1 and a market ExitShort when NBarsDown(Closes[4], BarsdownexitGC, true, true, true)[0] equals 1. BarsupexitGC=8 and BarsdownexitGC=7 count gold bars using the same strict comparisons as the respective entry indicators. SetStopLoss uses Stoploss=50 ticks with simulated stops disabled, and SetProfitTarget uses Takeprofit=550 ticks. The managed stop-market and limit target apply to any entry. The source sets IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30. The release directs the operator to turn off the session-close exit.
- **Filters and limits:** Calculate=Calculate.OnBarClose and BarsRequiredToTrade=20. The update returns unless BarsInProgress equals 0, the primary bar index is at least 1 and the gold bar index is at least 0. The class sets EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. There is no clock, weekday or separate flat-position test in the four order conditions.
- **Size:** Entries and gold-triggered exits pass Convert.ToInt32(DefaultQuantity) for the primary instrument. Order size comes from the platform. The class has no quantity input or scaling rule.
- **Documented set-up:** The December 2021 release, marked updated December 17, 2023, gives NQ 3,600-tick primary bars, Barsuplong=7, BarsupexitGC=8, Barsdownshort=9, BarsdownexitGC=7, Stoploss=50 and Takeprofit=550, with no exit on close. The March 2021 to March 2022 results sheet records NQ 36-range bars and no exit on close. The August 2, 2023 report lists three-minute GC and one-minute SI. Its Strategy 37 entry gives no named parameter values for those markets. The November 2026 book names NQ but gives no bar period or clock window for this deployment.
- **Needs:** NinjaTrader supplies NBarsUp and NBarsDown. The archived class adds Last-price range bars for NQ 12-21 at 27 and 81 ticks, 6B 12-21 at nine ticks and GC 02-22 at nine ticks. These series need historical ticks to build range bars. Only the primary and the fourth added series feed the trading indicators, and the orders target the primary instrument.
- **Limits:** The release describes 9,000-tick GC bars in its overview and nine-range GC bars in its exit instructions. It also reports a change from 36-range to 3,600-tick data and warns about simulated range bars. The downloadable class still requests four range series and reads the nine-range GC series for exits. Its native session-close default differs from the published setup. The four strategy lookbacks allow 1 in the property editor. Both bundled indicators declare a minimum BarCount of 2. The 2022 sheet header describes a one-tick secondary series. The downloadable strategy configures four range series.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-37.md:7-13`, `strategies/strategy-37.md:24-40`, `forwardtest/book.csv:1-1`, `forwardtest/book.csv:148-148`, `content/strategy-descriptions/2021-12-03-automated-trading-strategy-37/index.md:2-6`, `content/strategy-descriptions/2021-12-03-automated-trading-strategy-37/index.md:57-99`, `content/strategy-descriptions/2021-12-03-automated-trading-strategy-37/index.md:101-129`, `content/strategy-descriptions/2021-12-03-automated-trading-strategy-37/index.md:194-201`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:44-44`, `content/the-mudder-report/2023-08-02-the-mudder-report-30-7923-72823-week/index.md:155-166`, `downloads/gdrive/copy-of-strategy-37__1jT_3xiXyCy8szmgMbu157gJV58z0geih/src/Strategies/Strategy37.cs:30-35`, `downloads/gdrive/copy-of-strategy-37__1jT_3xiXyCy8szmgMbu157gJV58z0geih/src/Strategies/Strategy37.cs:38-65`, `downloads/gdrive/copy-of-strategy-37__1jT_3xiXyCy8szmgMbu157gJV58z0geih/src/Strategies/Strategy37.cs:67-81`, `downloads/gdrive/copy-of-strategy-37__1jT_3xiXyCy8szmgMbu157gJV58z0geih/src/Strategies/Strategy37.cs:85-118`, `downloads/gdrive/copy-of-strategy-37__1jT_3xiXyCy8szmgMbu157gJV58z0geih/src/Strategies/Strategy37.cs:120-155`, `downloads/gdrive/copy-of-strategy-37__1jT_3xiXyCy8szmgMbu157gJV58z0geih/src/Strategies/Strategy37.cs:304-327`, `downloads/gdrive/copy-of-strategy-37__1jT_3xiXyCy8szmgMbu157gJV58z0geih/src/Strategies/Strategy37.cs:623-646`, `downloads/gdrive/copy-of-strategy-37__1jT_3xiXyCy8szmgMbu157gJV58z0geih/src/Strategies/Strategy37.cs:882-905`, `downloads/gdrive/copy-of-strategy-37__1jT_3xiXyCy8szmgMbu157gJV58z0geih/src/Strategies/Strategy37.cs:1200-1223`, `downloads/gdrive/copy-of-strategy-37__1jT_3xiXyCy8szmgMbu157gJV58z0geih/src/Indicators/@NBarsUp.cs:53-85`, `downloads/gdrive/copy-of-strategy-37__1jT_3xiXyCy8szmgMbu157gJV58z0geih/src/Indicators/@NBarsDown.cs:53-85`, `downloads/gdrive/copy-of-strategy-37__1jT_3xiXyCy8szmgMbu157gJV58z0geih/src/Indicators/@NBarsUp.cs:89-93`, `downloads/gdrive/copy-of-strategy-37__1jT_3xiXyCy8szmgMbu157gJV58z0geih/src/Indicators/@NBarsDown.cs:88-92`, `content/strategy-descriptions/2026-07-25-wave-4-week-1-results-q3q4-forward/index.md:97-97`.

**Files.** [`Strategy37.cs`](../../downloads/gdrive/copy-of-strategy-37__1jT_3xiXyCy8szmgMbu157gJV58z0geih/src/Strategies/Strategy37.cs), [`@NBarsUp.cs`](../../downloads/gdrive/copy-of-strategy-37__1jT_3xiXyCy8szmgMbu157gJV58z0geih/src/Indicators/@NBarsUp.cs), [`@NBarsDown.cs`](../../downloads/gdrive/copy-of-strategy-37__1jT_3xiXyCy8szmgMbu157gJV58z0geih/src/Indicators/@NBarsDown.cs).

**The author's published back-tests and sheets.**

4 rows of the author's own result sheets and posts name this class (4 backtest), in 3 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | SI | 1 minute | 2022-07-01 to 2023-07-01 | $19,775 | 7.76 | -$1,625 | 23 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | GC | 3 minute | 2022-07-01 to 2023-07-01 | $10,890 | 5.03 | -$1,130 | 21 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | NQ | 36 range | 2021-03-01 to 2022-03-01 | $6,250 | 1.07 | -$10,750 | 404 | `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:44` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Tick 3600 | 2026-08-13 to 2026-11-13 | 18 | -$1,680 | -1.26 |  |

The class at its code defaults with one change: the contract month written into its code (`6B 12-21`, `GC 02-22`, `NQ 12-21`) replaced by the current one, as the author tells subscribers to do, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 3-minute bars (documented on Tick bars); `Barsuplong=7`, `BarsupexitGC=8`, `Barsdownshort=9`, `BarsdownexitGC=7`, `Stoploss=50`, `Takeprofit=550`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `LongEntryRequiresUpBar=True`, `LongEntryRequiresHigherHigh=True`, `LongEntryRequiresHigherLow=True`, `LongExitRequiresUpBar=True`, `LongExitRequiresHigherHigh=True`, `LongExitRequiresHigherLow=True`, `ShortEntryRequiresDownBar=True`, `ShortEntryRequiresLowerHigh=True`, `ShortEntryRequiresLowerLow=True`, `ShortExitRequiresDownBar=True`, `ShortExitRequiresLowerHigh=True`, `ShortExitRequiresLowerLow=True`.
- **To know before running it:** Documented on Tick bars. The added data series follows the market on the chart (the author's code fixes one contract). Adds another instrument: 6B 12-26. Adds another instrument: GC 12-26. Needs tick data: the four added range series require historical Last ticks on the primary instrument, 6B and GC even when the primary chart uses minutes.
- **Comparison with the author's class:** 76 identical trades on NQ, 3-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (Standard fills too, slippage 0, modeled costs, the reference set-up of the study, with `IsExitOnSessionCloseStrategy` False in the Analyzer).
- **State:** identical to the author's class at the reference set-up; the search is running.
