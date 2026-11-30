# Strategy 54: the author's open-source classes

Written 2026-11-30 16:25 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-54.md`](../../strategies/strategy-54.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 54 A | NQ | Core | live | 113 | 107 | 21.5 | 0.78 | -$9,255 | -$82 | -$15,240 |
| Strategy 54 B | NQ | Core | live | 50 | 576 | 27.3 | 0.82 | -$32,655 | -$653 | -$39,615 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, lines 191, 233). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy54_Enhanced`

*Version:* "Enhanced" build of the author's 2026 forward-test package (v4).

This strategy trades price-momentum crossovers confirmed by on-balance volume and volume momentum. It can trade either direction during a configurable Central-time window and manages each entry with a tick stop and profit target.

- **Entry rule:** On each eligible primary bar close, a long market order requires OBV to rise from the previous bar, the MACD of close-price ROC to cross above its own average within one bar, and the current MACD of volume ROC to be strictly above its own average. A short market order requires OBV to be flat or falling, the price MACD to cross below its average within one bar, and the current volume MACD to be strictly below its average. Direction=TradeDir.Both allows both entries. The code checks long entry, long exit, short entry and short exit in that order.
- **Exits:** Inside the window, a downward price-MACD crossover within one bar and flat or falling OBV submit a long market exit. An upward crossover within one bar and rising OBV submit a short market exit. Neither exit requires volume-MACD confirmation. Each entry has a stop-market order at SL=100 ticks and a limit target at TP=300 ticks. With FlattenAtWindowEnd=true, an outside-window bar close submits a market exit for an open position and returns. With flattening off, outside-window bars still skip the signal exits. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the native session-close exit.
- **Filters and limits:** EnableTimeFilter=true compares the primary bar timestamp to StartTime=130000 inclusive and EndTime=154500 exclusive on the US Central platform clock. An earlier end than start wraps the window over midnight. Matching times produce an empty window. The update ignores nonprimary series and requires CurrentBars[0] to reach 1. BarsRequiredToTrade=20 is the platform trade minimum. EntriesPerDirection=1 limits entries per side.
- **Size:** Quantity=1 is the default fixed number of contracts per entry. The same quantity is passed to the signal exits and the outside-window exit.
- **Documented set-up:** The July 2026 Q3/Q4 table lists NQ, 28-minute bars, both sides and 13:00–15:45 US Central. The source encodes that window with EnableTimeFilter=true, StartTime=130000, EndTime=154500 and FlattenAtWindowEnd=true. Its other settings are Direction=TradeDir.Both, Quantity=1, SL=100 and TP=300. The forward-test book subsequently lists NQ Core deployments 54 A from July 27 and 54 B from September 28 without giving a class name or bar settings.
- **Needs:** NinjaTrader supplies OBV(Close), ROC(Close, 14), MACD on that ROC with periods 12, 26 and 9, VOL(Close), ROC of VOL with period 14 and a second MACD on that volume ROC with periods 12, 26 and 9. All run on the primary series at Calculate.OnBarClose. The class adds no secondary series and requests no tick data.
- **Limits:** Outside NQ the class prints an instrument warning and continues. The source checks the time window at bar close, so the first flatten signal can occur after the stated end. The later book does not identify which class runs either lettered deployment.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2022-09-16-automated-trading-strategy-54/index.md:27-31`, `content/strategy-descriptions/2022-09-16-automated-trading-strategy-54/index.md:55-68`, `content/strategy-descriptions/2022-09-16-automated-trading-strategy-54/index.md:141-143`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:2-5`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:22-24`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:87-97`, `strategies/strategy-54.md:30-31`, `strategies/strategy-54.md:59-59`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-3`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:21-21`, `forwardtest/book.csv:1-1`, `forwardtest/book.csv:191-191`, `forwardtest/book.csv:233-233`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy54_Enhanced.cs:14-23`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy54_Enhanced.cs:25-36`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy54_Enhanced.cs:40-71`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy54_Enhanced.cs:73-96`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy54_Enhanced.cs:99-125`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy54_Enhanced.cs:127-159`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy54_Enhanced.cs:161-194`.

**Files.** [`Strategy54_Enhanced.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy54_Enhanced.cs).

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 forward test), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | NQ | 28 minute | 2026-07-19 to 2026-07-24 | $0 | — | $0 | 0 | `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 28 | 2019-01-01 to 2026-11-13 | 389 | -$1,485 | -0.04 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 28-minute bars; `SL=100`, `TP=300`, `EnableTimeFilter=true`, `StartTime=130000`, `EndTime=154500`, `FlattenAtWindowEnd=true`, `Quantity=1`, `Direction=Both`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `PriceRocPeriod=14`, `PriceMacdFastPeriod=12`, `PriceMacdSlowPeriod=26`, `PriceMacdSignalPeriod=9`, `VolumeRocPeriod=14`, `VolumeMacdFastPeriod=12`, `VolumeMacdSlowPeriod=26`, `VolumeMacdSignalPeriod=9`, `PriceCrossLookback=1`.
- **To know before running it:** The class prints an instrument warning on ES, MES and MNQ and continues trading.
- **Comparison with the author's class:** 389 identical trades on NQ, 28-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.
