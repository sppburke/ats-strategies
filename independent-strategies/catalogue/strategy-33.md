# Strategy 33: the author's open-source classes

Written 2026-12-01 03:08 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-33.md`](../../strategies/strategy-33.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 33 | NQ | Observe | armed | 4 | 2 | 50 | 0.84 | -$485 | -$121 | -$3,115 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 125). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering. Deployments are matched to classes by the strategy number only: the site does not say which version ran, with which settings, or how many copies.

## Classes

### `Strategy33`

*Version:* the author's release.

Strategy33 uses a pair of momentum crosses on an added NQ 3,600-tick series to choose direction. A strict volume comparison confirms each entry, and the primary bar close determines when the strategy checks the signal.

- **Entry rule:** On a primary bar close, CrossAbove(MACD1.Default, MACD1.Avg, 1) and CrossAbove(DoubleStochastics1, RSS1, 1) must both be true, and VOL1[0] must be strictly greater than VOL1[1] times Vol7. The strategy then calls EnterLong at market. For EnterShort at market, both CrossBelow tests must be true over one bar, and the current volume must be strictly less than the same product. Equality blocks either entry. MACD uses 12, 26 and 9, Double Stochastics uses 10 and RSS uses 10, 40 and 5. All are constructed with Closes[1], as is VOL.
- **Exits:** An opposite managed market entry can reverse the position. The source sets IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30, so native session-close handling can flatten it. It places no protective stops, targets or stand-alone exit orders.
- **Filters and limits:** Calculate=Calculate.OnBarClose. The code returns on secondary callbacks and until both zero-based CurrentBars indices reach 1. BarsRequiredToTrade=20, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. Vol7=1 is an integer multiplier with a minimum of 1. There is no time-of-day, day-of-week or P&L filter.
- **Size:** Each entry passes Convert.ToInt32(DefaultQuantity) and an empty signal name. The class has no separate sizing control or scaling rule.
- **Documented set-up:** The September 2021 release specifies NQ 36-range primary bars, paired one-bar crosses and a one-bar volume comparison. The December 2021 ES chart used 18-range primary bars with the session-close exit disabled. The March 2021–March 2022 table also gives NQ 36-range bars under its 17:00 Eastern autoclose heading, plus GC 9-range and RTY 36-range bars with the session-close exit disabled. The release page, updated April 7, 2023, says the author stopped using range bars because of discrepancies between backtests and real-time results, and switched the embedded 36-range series to 3,600 ticks. The master table for December 1, 2021 through December 1, 2022 lists NQ 18-minute bars with Vol7=1 and a 17:00 Eastern session close (16:00 Central). The author specifies CME US Index Futures ETH trading hours. The sheet gives no separate entry window.
- **Needs:** The archived source adds NQ 06-23, 3,600-tick Last bars and uses the built-in MACD, DoubleStochastics, RSS and VOL indicators on that series. Historical signals require tick data for the secondary bars. The class selects OrderFillResolution=OrderFillResolution.High, OrderFillResolutionType=BarsPeriodType.Tick and OrderFillResolutionValue=1 in its defaults. The author documents Standard fill resolution for multi-series backtests.
- **Limits:** The source description says “36 range, no exit on close” even though the executable default enables the native session-close exit and the release instructions say to exit on close. The release's hourly-chart caption separately says the strategy holds through the close. The prose describes a 100% volume increase or decrease. At Vol7=1 the code requires only that current volume be strictly above or below the prior volume, respectively. The master sheet mentions a one-tick secondary series in its general header. The released class itself adds one 3,600-tick series.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-33.md:19-32`, `strategies/strategy-33.md:42-50`, `forwardtest/book.csv:125-125`, `content/strategy-descriptions/2021-09-28-automated-trading-strategy-33-subscriber/index.md:2-5`, `content/strategy-descriptions/2021-09-28-automated-trading-strategy-33-subscriber/index.md:51-57`, `content/strategy-descriptions/2021-09-28-automated-trading-strategy-33-subscriber/index.md:61-92`, `content/strategy-descriptions/2021-09-28-automated-trading-strategy-33-subscriber/index.md:133-133`, `content/ats-research/2021-12-22-do-our-strategies-work-on-the-e-mini/index.md:86-90`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:37-39`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:1-1`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:72-72`, `content/the-mudder-report/2022-12-12-the-mudder-report-20-120422-121022/index.md:136-139`, `content/ats-research/2022-02-25-2021-fy-cumulative-net-profit-charts/index.md:192-196`, `content/the-mudder-report/2021-11-14-the-mudder-report-weekly-update-1172021/index.md:69-73`, `downloads/gdrive/copy-of-strategy-33-nt8__1W-mDsRejBKzZQSMhPTZlkmDwXgVHXY3b/src/Strategies/Strategy33.cs:25-34`, `downloads/gdrive/copy-of-strategy-33-nt8__1W-mDsRejBKzZQSMhPTZlkmDwXgVHXY3b/src/Strategies/Strategy33.cs:38-66`, `downloads/gdrive/copy-of-strategy-33-nt8__1W-mDsRejBKzZQSMhPTZlkmDwXgVHXY3b/src/Strategies/Strategy33.cs:68-84`, `downloads/gdrive/copy-of-strategy-33-nt8__1W-mDsRejBKzZQSMhPTZlkmDwXgVHXY3b/src/Strategies/Strategy33.cs:86-110`.

**Files.** [`Strategy33.cs`](../../downloads/gdrive/copy-of-strategy-33-nt8__1W-mDsRejBKzZQSMhPTZlkmDwXgVHXY3b/src/Strategies/Strategy33.cs).

**The author's published back-tests and sheets.**

7 rows of the author's own result sheets and posts name this class (7 backtest), in 3 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 18 minute | 2021-12-01 to 2022-12-01 | $51,620 | 1.91 | -$18,845 | 45 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:72` |
| backtest | NQ | 36 range | 2021-03-01 to 2022-03-01 | $57,595 | 1.16 | -$61,650 | 503 | `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:39` |
| backtest | RTY | 36 range | 2021-03-01 to 2022-03-01 | $18,360 | 1.38 | -$6,060 | 134 | `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:38` |
| backtest | GC | 9 range | 2021-03-01 to 2022-03-01 | -$11,800 | 0.89 | -$24,710 | 127 | `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:37` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Range 36 | 2026-08-13 to 2026-11-13 | 44 | -$19,025 | -1.29 |  |

The class at its code defaults with one change: the contract month written into its code (`NQ 06-23`) replaced by the current one, as the author tells subscribers to do, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 18-minute bars; `Vol7=1`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSignalPeriod=9`, `DoubleStochasticsPeriod=10`, `RssFastPeriod=10`, `RssSlowPeriod=40`, `RssRsiPeriod=5`, `MacdCrossLookback=1`, `OscillatorCrossLookback=1`, `VolumeLookback=1`.
- **To know before running it:** The added data series follows the market on the chart (the author's code fixes one contract). Needs tick data: the 3,600-tick secondary drives every signal. Local coverage starts in late November 2025. The original-period replay had no trades and the after-publication replay had trades. Use matching NQ 12-26 Last data for the parity comparison.
- **Comparison with the author's class:** 55 identical trades on NQ, 18-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (Standard fills too, slippage 0, modeled costs, the reference set-up of the study).
- **State:** search finished; the final comparison runs are queued.
