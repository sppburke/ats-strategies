# Strategy 35: the author's open-source classes

Written 2026-12-01 03:09 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-35.md`](../../strategies/strategy-35.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 35 | NQ | Observe | armed | 4 | 2 | 50 | 0.84 | -$485 | -$121 | -$3,115 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 127). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering. Deployments are matched to classes by the strategy number only: the site does not say which version ran, with which settings, or how many copies.

## Classes

### `Strategy35`

*Version:* the author's release.

At each primary bar close, Strategy35 checks two crossovers and a volume comparison on its added NQ range bars. A long or short market entry requires all three conditions for that side, and an opposing entry reverses the position.

- **Entry rule:** For a long, CrossAbove(MACD1.Default, MACD1.Avg, 1) and CrossAbove(DoubleStochastics1, RSS1, 1) must both be true, and VOL1[0] must be strictly greater than VOL1[1] * Vol7. For a short, both CrossBelow tests must be true with the same one-bar lookback, and VOL1[0] must be strictly less than VOL1[1] * Vol7. Equality in the volume comparison produces neither entry. All four indicators use Closes[1]. The strategy submits EnterLong or EnterShort at the primary bar-close callback.
- **Exits:** An opposite managed market entry can reverse the position. There is no explicit stop, profit target or timed exit. The source sets IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30. The published setup turns the native session-close exit off.
- **Filters and limits:** Calculate=Calculate.OnBarClose. BarsInProgress must be 0, and CurrentBars[0] and CurrentBars[1] must both be at least 1. BarsRequiredToTrade=20. Vol7=1 by default with an integer minimum of 1. No day, time-of-day or P&L filter appears in the signal.
- **Size:** Each market entry passes Convert.ToInt32(DefaultQuantity) with an empty signal name. The class leaves the quantity value to the platform. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries limit same-direction entries.
- **Documented set-up:** The October 13, 2021 release specifies an NQ 669-tick primary, a 36-range series for the volume condition, one-bar crossover lookbacks, MACD(12, 26, 9), DoubleStochastics(10), RSS(10, 40, 5) and no exit on close. On November 27, 2021 the author also reported optimizing Strategy 35 on GC. Its GC table shows 333-tick bars and disables the session-close exit. The January 19, 2022 portfolio update reaffirmed the 669-tick setup. The NQ row for March 1, 2021 through March 1, 2022 repeats 669 ticks and no exit on close. The post, marked updated April 7, 2023, says embedded 36-range bars changed to 3,600 ticks. The archived class still loads 36-range bars. The 2026 forward-test row gives no bar size or session window.
- **Needs:** The archived strategy adds 36-range Last bars for NQ 09-21 and passes Closes[1] to NinjaTrader MACD, DoubleStochastics, RSS and VOL. RSS uses its first two settings for the EMA spread and its third for the RSI of that spread. The release bundle includes NinjaTrader indicator sources. Historical range bars and the documented tick primary require tick data.
- **Limits:** The author says the unusual 669-tick period was discovered by accident and published the strategy with that qualification. The release mentions 3,600-tick volume in the entry text as well as a 36-range series in the setup. The executable statements use the 36-range series for all four indicators and compare volume directly to the preceding bar times Vol7.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-35.md:19-25`, `strategies/strategy-35.md:30-50`, `content/strategy-descriptions/2021-10-13-automated-trading-strategy-35/index.md:2-5`, `content/strategy-descriptions/2021-10-13-automated-trading-strategy-35/index.md:43-53`, `content/strategy-descriptions/2021-10-13-automated-trading-strategy-35/index.md:55-79`, `content/ats-research/2021-11-27-how-well-do-our-strategies-work-on/index.md:46-50`, `content/ats-research/2022-01-19-automated-trading-strategies-january/index.md:108-114`, `content/ats-research/2021-11-27-how-well-do-our-strategies-work-on/index.md:42-42`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:42-42`, `content/ats-research/2022-02-25-2021-fy-cumulative-net-profit-charts/index.md:190-196`, `forwardtest/book.csv:127-127`, `downloads/gdrive/copy-of-strategy-35-nt8__1cnli54VduppcRnuln-OWBOpkOrxx6UI5/src/Strategies/Strategy35.cs:25-61`, `downloads/gdrive/copy-of-strategy-35-nt8__1cnli54VduppcRnuln-OWBOpkOrxx6UI5/src/Strategies/Strategy35.cs:62-74`, `downloads/gdrive/copy-of-strategy-35-nt8__1cnli54VduppcRnuln-OWBOpkOrxx6UI5/src/Strategies/Strategy35.cs:77-109`, `downloads/gdrive/copy-of-strategy-35-nt8__1cnli54VduppcRnuln-OWBOpkOrxx6UI5/src/Indicators/@RSS.cs:49-51`, `downloads/gdrive/copy-of-strategy-35-nt8__1cnli54VduppcRnuln-OWBOpkOrxx6UI5/src/Indicators/@RSS.cs:57-72`.

**Files.** [`Strategy35.cs`](../../downloads/gdrive/copy-of-strategy-35-nt8__1cnli54VduppcRnuln-OWBOpkOrxx6UI5/src/Strategies/Strategy35.cs).

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 backtest), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 669 tick | 2021-03-01 to 2022-03-01 | $51,625 | 1.16 | -$103,190 | 236 | `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:42` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Tick 669 | 2026-08-13 to 2026-11-13 | 133 | -$31,435 | -1.16 |  |

The class at its code defaults with one change: the contract month written into its code (`NQ 09-21`) replaced by the current one, as the author tells subscribers to do, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 30-minute bars (documented on Tick bars); `Vol7=1`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSignalPeriod=9`, `DoubleStochasticsPeriod=10`, `RssFastPeriod=10`, `RssSlowPeriod=40`, `RssRsiPeriod=5`, `MacdCrossLookback=1`, `OscillatorCrossLookback=1`, `VolumeLookback=1`.
- **To know before running it:** Documented on Tick bars. The added data series follows the market on the chart (the author's code fixes one contract). Needs tick data: both the documented 669-tick primary and the added 36-range bars require historical ticks. The November 2026 audit found tick history on the test machine only from late November 2025, so earlier minute-primary study runs also require additional ticks.
- **Comparison with the author's class:** 25 identical trades on NQ, 30-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (Standard fills too, slippage 0, modeled costs, the reference set-up of the study, with `IsExitOnSessionCloseStrategy` False in the Analyzer).
- **State:** identical to the author's class at the reference set-up; the search is running.
