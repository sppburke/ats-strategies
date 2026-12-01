# Strategy 34: the author's open-source classes

Written 2026-12-01 03:08 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-34.md`](../../strategies/strategy-34.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 34 | NQ | Observe | armed | 4 | 2 | 50 | 0.84 | -$485 | -$121 | -$3,115 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 126). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering. Deployments are matched to classes by the strategy number only: the site does not say which version ran, with which settings, or how many copies.

## Classes

### `Strategy34`

*Version:* the author's release.

Strategy 34 submits a market order when MACD and Double Stochastics cross their respective comparison lines in the same direction and volume confirms that side. It checks these signals on primary bar closes using indicators from a separate 36-range NQ series.

- **Entry rule:** With Calculate=Calculate.OnBarClose, only BarsInProgress 0 processes orders. A long requires CrossAbove(MACD1.Default, MACD1.Avg, 1) and CrossAbove(DoubleStochastics1, RSS1, 1), with secondary-series VOL1[0] strictly greater than VOL1[1] multiplied by Vol7. A short requires the corresponding two CrossBelow calls with lookback 1 and VOL1[0] strictly less than that product. Equality fails both volume tests. Each qualifying branch submits an unnamed managed market entry on the primary instrument at the decision bar close.
- **Exits:** An opposite managed entry can reverse the position. The class sets IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30. The NQ result sheet turns the session-close exit off. The class has no explicit exit order, stop or profit target.
- **Filters and limits:** BarsRequiredToTrade=20. The code additionally requires CurrentBars[0] and CurrentBars[1] to be at least 1. Vol7=1 compares the current secondary-bar volume to the immediately preceding secondary-bar volume at its actual size. Vol7 accepts positive integers. Both entries are available throughout the selected session with no coded time or weekday window.
- **Size:** EnterLong and EnterShort each use Convert.ToInt32(DefaultQuantity) with an empty signal name. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries limit entries in each direction. The source does not assign a contract quantity.
- **Documented set-up:** The October 2021 release specifies NQ with 1,000-tick primary bars, MACD(12,26,9), DoubleStochastics(10), RSS(10,40,5) and a one-bar crossover and volume lookback. The November 2021 GC table used 250 ticks and disabled the session-close exit. The December 2021 ES table used 1,000 ticks and also disabled that exit. In January 2022 the author identified 1,000 ticks for both NQ and ES. For March 1, 2021 through March 1, 2022, the NQ row explicitly disables the session-close exit and gives no entry hours. The ES row also uses 1,000 ticks and carries the sheet's general 5:00 p.m. Eastern autoclose, or 4:00 p.m. Central. The release page updated April 7, 2023 describes replacing the embedded 36-range bars with 3,600-tick bars. The archived download still adds the 36-range series.
- **Needs:** The strategy adds Last data for NQ 09-21 as 36-range bars. MACD, DoubleStochastics, RSS and VOL all take Closes[1]. RSS applies RSI to the difference of two EMAs and takes a five-bar simple average of that RSI. These are bundled NinjaTrader indicators. Both the documented primary tick bars and the secondary range bars require historical tick data.
- **Limits:** The release page says both “EXIT ON CLOSE” and that the strategy does not close at the end of the day. The executable default enables the native exit, while the NQ table row explicitly disables it. The article describes a percentage change in volume. At Vol7=1 even a one-unit volume increase or decrease satisfies the corresponding strict inequality. The forward-test book gives the strategy number and market but does not specify its primary bars, secondary series, entry hours or session-close choice. Strategy 35 uses the same entry logic and 36-range secondary series, so choosing the same primary bars and settings removes the original bar-period distinction.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-34.md:21-32`, `strategies/strategy-34.md:33-50`, `forwardtest/book.csv:1-1`, `forwardtest/book.csv:126-126`, `content/strategy-descriptions/2021-10-04-automated-trading-strategy-34/index.md:2-5`, `content/strategy-descriptions/2021-10-04-automated-trading-strategy-34/index.md:43-77`, `content/strategy-descriptions/2021-10-04-automated-trading-strategy-34/index.md:118-118`, `content/ats-research/2021-11-27-how-well-do-our-strategies-work-on/index.md:42-46`, `content/ats-research/2021-11-27-how-well-do-our-strategies-work-on/index.md:58-58`, `content/ats-research/2021-12-22-do-our-strategies-work-on-the-e-mini/index.md:86-92`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `content/ats-research/2022-01-19-automated-trading-strategies-january/index.md:108-114`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:40-41`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:80-80`, `downloads/gdrive/copy-of-strategy-34-nt8__1pt19_yOC5WS8ioFAa4WSi9lo2WfofcL8/src/Strategies/Strategy34.cs:25-34`, `downloads/gdrive/copy-of-strategy-34-nt8__1pt19_yOC5WS8ioFAa4WSi9lo2WfofcL8/src/Strategies/Strategy34.cs:38-63`, `downloads/gdrive/copy-of-strategy-34-nt8__1pt19_yOC5WS8ioFAa4WSi9lo2WfofcL8/src/Strategies/Strategy34.cs:64-74`, `downloads/gdrive/copy-of-strategy-34-nt8__1pt19_yOC5WS8ioFAa4WSi9lo2WfofcL8/src/Strategies/Strategy34.cs:77-109`, `downloads/gdrive/copy-of-strategy-34-nt8__1pt19_yOC5WS8ioFAa4WSi9lo2WfofcL8/src/Indicators/@RSS.cs:59-72`, `downloads/gdrive/copy-of-strategy-34-nt8__1pt19_yOC5WS8ioFAa4WSi9lo2WfofcL8/src/Indicators/@VOL.cs:59-62`, `downloads/gdrive/copy-of-strategy-35-nt8__1cnli54VduppcRnuln-OWBOpkOrxx6UI5/src/Strategies/Strategy35.cs:38-109`, `forwardtest/members.md:1415-1415`.

**Files.** [`Strategy34.cs`](../../downloads/gdrive/copy-of-strategy-34-nt8__1pt19_yOC5WS8ioFAa4WSi9lo2WfofcL8/src/Strategies/Strategy34.cs).

**The author's published back-tests and sheets.**

4 rows of the author's own result sheets and posts name this class (4 backtest), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | ES | 1000 tick | 2021-03-01 to 2022-03-01 | $35,550 | 1.25 | -$30,062 | 339 | `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:41` |
| backtest | NQ | 1000 tick | 2021-03-01 to 2022-03-01 | $34,745 | 1.12 | -$82,020 | 189 | `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:40` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Tick 1000 | 2026-08-13 to 2026-11-13 | 112 | -$12,815 | -0.54 |  |

The class at its code defaults with one change: the contract month written into its code (`NQ 09-21`) replaced by the current one, as the author tells subscribers to do, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 30-minute bars (documented on Tick bars); `Vol7=1`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSignalPeriod=9`, `DoubleStochasticsPeriod=10`, `RssFastPeriod=10`, `RssSlowPeriod=40`, `RssRsiPeriod=5`, `MacdCrossLookback=1`, `OscillatorCrossLookback=1`, `VolumeLookback=1`.
- **To know before running it:** Documented on Tick bars. The added data series follows the market on the chart (the author's code fixes one contract). Needs tick data: both classes require Last ticks for 36-range secondary bars even on minute primary bars. The earlier test-machine audit found coverage starting in late November 2025. The release post describes a 3,600-tick secondary series, while the downloadable class configures 36-range bars. Compare trade lists on NQ 12-26 with both classes using the same Last ticks and trading hours. The reference hard-codes that secondary contract.
- **Comparison with the author's class:** 25 identical trades on NQ, 30-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (Standard fills too, slippage 0, modeled costs, the reference set-up of the study, with `IsExitOnSessionCloseStrategy` False in the Analyzer).
- **State:** identical to the author's class at the reference set-up; the search is running.
