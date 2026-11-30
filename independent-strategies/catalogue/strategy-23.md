# Strategy 23: the author's open-source classes

Written 2026-11-30 16:25 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-23.md`](../../strategies/strategy-23.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 23 | NQ | Qualified | live | 48 | 32 | 40.6 | 1.16 | $1,890 | $39 | -$5,115 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 83). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy23`

*Version:* the author's release.

Strategy 23 enters on a cross of the current bid or ask against a 180-bar volume-weighted moving average of closing prices. An opposing cross of the MACD line against its signal line exits the position, and the strategy also enables the native session-close exit.

- **Entry rule:** With Calculate=Calculate.OnBarClose, the long condition calls CrossAbove(GetCurrentBid(0), VWMA1, 1) and submits an EnterLong market order. The short condition calls CrossBelow(GetCurrentAsk(0), VWMA1, 1) and submits an EnterShort market order. Both tests use the current scalar quote for the primary series, VWMA(Close, 180) and a one-bar lookback. The long test requires a strict cross above and the short test a strict cross below. Each call supplies one current bid or ask value and the VWMA history. The strategy does not read a previous quote. The code checks long first and short second in independent conditions, with no flat-position test.
- **Exits:** After checking both entries on the same bar close, the class tests MACD(Close, 12, 26, 9). When the MACD line crosses strictly below its Avg signal line over one bar, ExitLong submits a market exit. A cross strictly above over one bar calls ExitShort. All four order calls use empty signal names. The class sets IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30. It sets no stop or profit target.
- **Filters and limits:** BarsInProgress must equal 0 and CurrentBars[0] must be at least 1 for the method to reach the signal checks. Native defaults include BarsRequiredToTrade=20, EntriesPerDirection=1, EntryHandling=EntryHandling.AllEntries and StartBehavior=StartBehavior.WaitUntilFlat. Both directions are available throughout the trading session. The code has no clock, weekday or profit-and-loss gate.
- **Size:** Every entry and explicit exit passes Convert.ToInt32(DefaultQuantity). The release specifies one contract. There is no position-dependent sizing or custom quantity setting.
- **Documented set-up:** The July 2021 release specifies NQ, VWMA period 180 and MACD fast 12, slow 26 and smooth 9. It describes Wednesdays and Fridays from 10:00 to 16:00 Eastern (09:00 to 15:00 Central) as an observation. The class has no corresponding entry filters. A December 2021 comparison covers MNQ and NQ from August 1, 2020 to August 1, 2021. The sheet for the year ending March 1, 2022 lists NQ 36-range bars in both directions from March 1, 2021. The December 2022 equity futures master sheet lists ES 23-minute bars from December 1, 2021 to December 1, 2022 with parameters marked na. Both sheets specify a 17:00 Eastern (16:00 Central) autoclose and a one-tick secondary series. The December report specifies CME US Index Futures ETH.
- **Needs:** The source calls the native VWMA and MACD indicators on Close and adds both to the chart. VWMA weights each bar by its volume. The MACD line is the difference between its fast and slow exponential averages, and Avg is the smoothed MACD line. The class reads the current bid and ask for series zero. It adds no secondary series and requests no tick replay.
- **Limits:** The release describes a bid cross for the short entry. The code tests GetCurrentAsk(0) for the short and GetCurrentBid(0) for the long. Each cross receives the current scalar quote and a VWMA series. The class sets OrderFillResolution=OrderFillResolution.Standard and Slippage=0. The author’s Analyzer instructions specify High resolution on tick data. The one-tick secondary series in the published setup supplies fill data. Strategy23 itself adds no series.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2021-07-23-automated-trading-strategy-23/index.md:2-16`, `content/strategy-descriptions/2021-07-23-automated-trading-strategy-23/index.md:21-31`, `content/strategy-descriptions/2021-07-23-automated-trading-strategy-23/index.md:45-69`, `content/strategy-descriptions/2021-07-23-automated-trading-strategy-23/index.md:87-99`, `content/strategy-descriptions/2021-07-23-automated-trading-strategy-23/index.md:120-123`, `strategies/strategy-23.md:27-40`, `forwardtest/book.csv:83-83`, `downloads/gdrive/copy-of-strategy-23__1llCGApwTkmML5pl3RtGCClmwDX3jV4nE/src/Strategies/Strategy23.cs:25-56`, `downloads/gdrive/copy-of-strategy-23__1llCGApwTkmML5pl3RtGCClmwDX3jV4nE/src/Strategies/Strategy23.cs:58-80`, `downloads/gdrive/copy-of-strategy-23__1llCGApwTkmML5pl3RtGCClmwDX3jV4nE/src/Strategies/Strategy23.cs:82-106`, `downloads/gdrive/copy-of-strategy-23__1llCGApwTkmML5pl3RtGCClmwDX3jV4nE/src/Indicators/@VWMA.cs:27-36`, `downloads/gdrive/copy-of-strategy-23__1llCGApwTkmML5pl3RtGCClmwDX3jV4nE/src/Indicators/@MACD.cs:77-101`, `downloads/gdrive/copy-of-strategy-23__1llCGApwTkmML5pl3RtGCClmwDX3jV4nE/src/Indicators/@MACD.cs:104-117`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:28-28`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:1-8`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:42-42`, `content/the-mudder-report/2022-12-12-the-mudder-report-20-120422-121022/index.md:86-87`, `content/the-mudder-report/2022-12-12-the-mudder-report-20-120422-121022/index.md:136-139`, `content/ats-research/2021-07-21-july-update-our-automated-trading/index.md:81-83`, `content/the-mudder-report/2021-11-14-the-mudder-report-weekly-update-1172021/index.md:69-73`, `content/ats-research/2022-01-19-automated-trading-strategies-january/index.md:90-92`, `content/ats-research/2021-12-08-which-automated-strategy-is-best/index.md:41-47`, `forwardtest/book.csv:1-1`.

**Files.** [`Strategy23.cs`](../../downloads/gdrive/copy-of-strategy-23__1llCGApwTkmML5pl3RtGCClmwDX3jV4nE/src/Strategies/Strategy23.cs), [`@VWMA.cs`](../../downloads/gdrive/copy-of-strategy-23__1llCGApwTkmML5pl3RtGCClmwDX3jV4nE/src/Indicators/@VWMA.cs), [`@MACD.cs`](../../downloads/gdrive/copy-of-strategy-23__1llCGApwTkmML5pl3RtGCClmwDX3jV4nE/src/Indicators/@MACD.cs).

**The author's published back-tests and sheets.**

3 rows of the author's own result sheets and posts name this class (3 backtest), in 3 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | ES | 23 minute | 2021-12-01 to 2022-12-01 | $18,388 | 8.47 | -$1,075 | 24 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:42` |
| backtest | NQ | 36 range | 2021-03-01 to 2022-03-01 | $3,185 | 1.06 | -$8,590 | 291 | `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:28` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Range 36 | 2026-08-13 to 2026-11-13 | 239 | -$1,390 | -0.37 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): ES 23-minute bars; no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `VwmaPeriod=180`, `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSmooth=9`, `EntryCrossLookback=1`, `ExitCrossLookback=1`.
- **To know before running it:** Author's fills: the published tests used High order-fill resolution on one-tick data; this study fills on one-minute data, because tick history exists from late November 2025 only.
- **Comparison with the author's class:** 164 identical trades on NQ, 23-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.
