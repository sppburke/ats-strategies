# Strategy 38: the author's open-source classes

Written 2026-11-30 18:12 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-38.md`](../../strategies/strategy-38.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 38 | NQ | Observe | live | 4 | 6 | 0 | 0 | -$1,530 | -$382 | -$1,530 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 147). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy38`

*Version:* the author's release.

Strategy38 enters on consecutive up or down bars in the primary market and checks the 6B contract for exits. A tick stop and profit target protect both directions.

- **Entry rule:** On each eligible primary bar close, NBarsUp[0] equal to 1 submits a long market entry. With Barsuplong=7 the latest seven bars must each close strictly above the preceding close and their own open, with a strictly higher high and low than the preceding bar. The short test follows independently. NBarsDown[0] equal to 1 submits a short market entry. With Barsdownshort=9 the latest nine bars must each close strictly below the preceding close and their own open, with a strictly lower high and low than the preceding bar. A longer run can signal again on each qualifying close.
- **Exits:** A filled managed entry in the opposite direction reverses an open position. After checking both entries on a primary close, the strategy tests NBarsUp on Closes[3] with Barsupexitbond=7. When its current value equals 1, it submits a long market exit. Independently, a current NBarsDown value equal to 1 on the same 6B series with Barsdownexitbond=3 submits a short market exit. The 6B indicators use the same strict close-to-close test and all three directional conditions as their primary counterparts. The managed, non-simulated stop-market order uses Stoploss=50 ticks and the limit target uses Takeprofit=550 ticks for any entry. StopTargetHandling=StopTargetHandling.PerEntryExecution. The code defaults to IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30. The published setup turns session-close exits off.
- **Filters and limits:** Calculate=Calculate.OnBarClose and BarsRequiredToTrade=20. The method returns for BarsInProgress other than 0, CurrentBars[0] below 1 or CurrentBars[3] below 0. It applies no time-of-day or weekday condition. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries.
- **Size:** The two entry calls and both signal exit calls request Convert.ToInt32(DefaultQuantity) on the primary instrument. The class supplies no separate contract-count setting and sends no orders to 6B or GC.
- **Documented set-up:** The 2021-12-14 release specifies NQ 36-range bars, the 6B 9-range exit input, seven and nine primary bars for long and short entries and seven and three 6B bars for long and short exits. It gives a 50-tick stop, a 550-tick target and no session-close exit. The results sheet for 2021-03-01 through 2022-03-01 also identifies NQ 36-range with no session-close exit. The post, last updated 2023-04-07, says the author moved away from range bars and changed embedded 36-range bars to 3,600-tick bars. No intraday window or primary bar size accompanies the November 2026 NQ deployment.
- **Needs:** The package includes the built-in NBarsUp and NBarsDown sources. These indicators read the primary close and Closes[3]. In order, the six added Last series are NQ 12-21 at 27 range and 81 range, 6B 12-21 at 9 range, GC 02-22 at 9 range, then NQ 12-21 at 150 ticks and 9 range. Historical tick data are needed to construct the tick and range bars. Only the 6B secondary input appears in the trading conditions.
- **Limits:** The post calls 6B a bond contract and mentions 9,000-tick 6B exits in its rule list. The source reads a 9-range series for 6B, which the author’s instrument list identifies as British pound futures. The downloadable code also retains its original embedded bar types despite the later note about 3,600-tick bars. Its Description says “no exit on close” while its native session-close switch defaults to true. The 2022 sheet header describes a 1-tick secondary series. The only tick-bar series in the downloadable strategy uses 150 ticks. The strategy permits its four bar-count inputs to be set to 1, but both indicators declare a minimum BarCount of 2.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-38.md:7-13`, `strategies/strategy-38.md:29-40`, `forwardtest/book.csv:1-1`, `forwardtest/book.csv:147-147`, `content/strategy-descriptions/2021-12-14-automated-trading-strategy-38/index.md:2-7`, `content/strategy-descriptions/2021-12-14-automated-trading-strategy-38/index.md:55-81`, `content/strategy-descriptions/2021-12-14-automated-trading-strategy-38/index.md:83-125`, `content/strategy-descriptions/2021-12-14-automated-trading-strategy-38/index.md:184-191`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:45-45`, `downloads/gdrive/copy-of-strategy-38__15wSVKD_794_jFszVjuUiLkYGd48eLZOl/src/Strategies/Strategy38.cs:25-65`, `downloads/gdrive/copy-of-strategy-38__15wSVKD_794_jFszVjuUiLkYGd48eLZOl/src/Strategies/Strategy38.cs:67-85`, `downloads/gdrive/copy-of-strategy-38__15wSVKD_794_jFszVjuUiLkYGd48eLZOl/src/Strategies/Strategy38.cs:87-120`, `downloads/gdrive/copy-of-strategy-38__15wSVKD_794_jFszVjuUiLkYGd48eLZOl/src/Strategies/Strategy38.cs:122-158`, `downloads/gdrive/copy-of-strategy-38__15wSVKD_794_jFszVjuUiLkYGd48eLZOl/src/Strategies/Strategy38.cs:307-333`, `downloads/gdrive/copy-of-strategy-38__15wSVKD_794_jFszVjuUiLkYGd48eLZOl/src/Strategies/Strategy38.cs:551-577`, `downloads/gdrive/copy-of-strategy-38__15wSVKD_794_jFszVjuUiLkYGd48eLZOl/src/Strategies/Strategy38.cs:870-892`, `downloads/gdrive/copy-of-strategy-38__15wSVKD_794_jFszVjuUiLkYGd48eLZOl/src/Strategies/Strategy38.cs:1205-1227`, `content/ats-research/2021-11-10-2022-could-be-one-of-the-most-volatile/index.md:74-74`, `downloads/gdrive/copy-of-strategy-38__15wSVKD_794_jFszVjuUiLkYGd48eLZOl/src/Indicators/@NBarsUp.cs:53-93`, `downloads/gdrive/copy-of-strategy-38__15wSVKD_794_jFszVjuUiLkYGd48eLZOl/src/Indicators/@NBarsDown.cs:53-92`, `content/strategy-descriptions/2026-07-25-wave-4-week-1-results-q3q4-forward/index.md:97-97`.

**Files.** [`Strategy38.cs`](../../downloads/gdrive/copy-of-strategy-38__15wSVKD_794_jFszVjuUiLkYGd48eLZOl/src/Strategies/Strategy38.cs), [`@NBarsUp.cs`](../../downloads/gdrive/copy-of-strategy-38__15wSVKD_794_jFszVjuUiLkYGd48eLZOl/src/Indicators/@NBarsUp.cs), [`@NBarsDown.cs`](../../downloads/gdrive/copy-of-strategy-38__15wSVKD_794_jFszVjuUiLkYGd48eLZOl/src/Indicators/@NBarsDown.cs).

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 backtest), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 36 range | 2021-03-01 to 2022-03-01 | $10,345 | 1.12 | -$10,750 | 403 | `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:45` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Range 36 | 2026-08-13 to 2026-11-13 | 401 | -$7,275 | -0.80 |  |

The class at its code defaults with one change: the contract month written into its code (`6B 12-21`, `GC 02-22`, `NQ 12-21`) replaced by the current one, as the author tells subscribers to do, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 30-minute bars (documented on Range bars); `Barsuplong=7`, `Barsdownshort=9`, `Stoploss=50`, `Takeprofit=550`, `Barsupexitbond=7`, `Barsdownexitbond=3`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `LongEntryRequiresUpBar=True`, `LongEntryRequiresHigherHigh=True`, `LongEntryRequiresHigherLow=True`, `ShortEntryRequiresDownBar=True`, `ShortEntryRequiresLowerHigh=True`, `ShortEntryRequiresLowerLow=True`, `LongExitRequiresUpBar=True`, `LongExitRequiresHigherHigh=True`, `LongExitRequiresHigherLow=True`, `ShortExitRequiresDownBar=True`, `ShortExitRequiresLowerHigh=True`, `ShortExitRequiresLowerLow=True`.
- **To know before running it:** Documented on Range bars. The added data series follows the market on the chart (the author's code fixes one contract). Adds another instrument: 6B 12-26. Adds another instrument: GC 12-26. Needs tick data: the 150-tick and range series require historical Last ticks, including 6B and GC. The November 2026 reproduction report dates the test machine’s available tick history to late November 2025. The 2019–2025 portion before that date requires additional history.
- **Comparison with the author's class:** 9 identical trades on NQ, 30-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (Standard fills too, slippage 0, modeled costs, the reference set-up of the study, with `IsExitOnSessionCloseStrategy` False in the Analyzer).
- **State:** identical to the author's class at the reference set-up; the search is running.
