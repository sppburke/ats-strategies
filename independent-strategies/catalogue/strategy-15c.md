# Strategy 15c: the author's open-source classes

Written 2026-11-30 15:13 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

The forward-test table saved on 2026-11-17 has no deployment of this strategy number.

## Classes

### `Strategy15c_Enhanced`

*Version:* "Enhanced" build of the author's 2026 forward-test package (v4).

Strategy 15c looks for a stochastic crossing and a MACD crossing on the same bar, with the MACD signal line moving in the trade direction. It uses a morning entry window and can exit on an opposite MACD cross, outside the window or at session close.

- **Entry rule:** With Calculate=Calculate.OnBarClose, the strategy evaluates MACD(Close, 12, 26, 9) and DoubleStochasticsinput(MACD1.Diff, 10) on the primary series. In the session, a long requires CrossAbove(DoubleStochasticsinput1, DSbottom, 1), MACD1.Avg[1] < MACD1.Avg[0], CrossAbove(MACD1.Default, MACD1.Avg, 1) and Direction != TradeDir.Short. A short requires CrossBelow(DoubleStochasticsinput1, DStop, 1), MACD1.Avg[1] > MACD1.Avg[0], CrossBelow(MACD1.Default, MACD1.Avg, 1) and Direction != TradeDir.Long. Each branch submits a managed market entry for Quantity.
- **Exits:** Inside the window, after checking both entries, CrossAbove(MACD1.Default, MACD1.Avg, 1) submits ExitShort and CrossBelow(MACD1.Default, MACD1.Avg, 1) submits ExitLong, each as a market order for Quantity. On a bar close outside the window, FlattenAtWindowEnd=true submits ExitLong for a long position or ExitShort for a short position, each for Quantity. The outside-window branch then returns, even when flattening is off. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the native session-close exit. There is no price stop or target.
- **Filters and limits:** BarsInProgress != 0 or CurrentBars[0] < 1 returns immediately. BarsRequiredToTrade=20, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. With EnableTimeFilter=true, StartTime=71500 and EndTime=91500, the current bar timestamp passes when now >= StartTime && now < EndTime. The overnight branch uses now >= StartTime || now < EndTime when StartTime > EndTime. Disabling the filter passes every time. DSbottom=10 and DStop=90 set the crossing thresholds. Direction=TradeDir.Both allows either direction.
- **Size:** Quantity=1 is passed to each market entry and, through Convert.ToInt32(Quantity), to each explicit exit. The quantity property accepts positive integers.
- **Documented set-up:** The July 2026 Q3/Q4 forward-test table and the Enhanced source header specify NQ 57-minute bars, trading 07:15–09:15 on the US Central platform clock. The source defaults are EnableTimeFilter=true, StartTime=71500, EndTime=91500, FlattenAtWindowEnd=true, Quantity=1, Direction=TradeDir.Both, DSbottom=10 and DStop=90. The class sets OrderFillResolution=OrderFillResolution.Standard and Slippage=0.
- **Needs:** The primary series supplies Close to NinjaTrader MACD. The package's custom DoubleStochasticsinput reads MACD1.Diff and applies two stochastic normalizations with three-period EMA smoothing. The strategy adds no secondary series and requests no tick-level data.
- **Limits:** During data loading, a primary instrument whose master name differs from NQ triggers a printed warning. The check does not disable the strategy. With the time filter enabled and flattening disabled, MACD exits are skipped while the window is closed.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2021-06-07-automated-trading-strategy-15/index.md:2-4`, `strategies/strategy-15.md:20-24`, `strategies/strategy-15.md:29-31`, `strategies/strategy-15.md:41-41`, `strategies/strategy-15.md:67-73`, `forwardtest/book.csv:225-225`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:2-4`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:22-24`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-7`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy15c_Enhanced.cs:13-21`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy15c_Enhanced.cs:23-53`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy15c_Enhanced.cs:54-73`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy15c_Enhanced.cs:76-102`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy15c_Enhanced.cs:104-133`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy15c_Enhanced.cs:136-169`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/DoubleStochasticsinput.cs:33-42`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/DoubleStochasticsinput.cs:58-94`.

**Files.** [`Strategy15c_Enhanced.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy15c_Enhanced.cs), [`DoubleStochasticsinput.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/DoubleStochasticsinput.cs). Calls the author's indicator `DoubleStochasticsinput`.

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 forward test), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | NQ | 57 minute | 2026-07-19 to 2026-07-24 | $0 | — | $0 | 0 | `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 57 | 2019-01-01 to 2026-11-13 | 101 | $33,565 | 0.65 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 57-minute bars; `DSbottom=10`, `DStop=90`, `EnableTimeFilter=true`, `StartTime=71500`, `EndTime=91500`, `FlattenAtWindowEnd=true`, `Quantity=1`, `Direction=Both`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSmoothPeriod=9`, `DoubleStochasticPeriod=10`, `StochasticCrossLookback=1`, `MacdCrossLookback=1`, `MacdSlopeLookback=1`.
- **To know before running it:** Uses the author's indicator DoubleStochasticsinput. The source prints a warning on instruments other than NQ and continues trading. Use the US Central platform clock for the documented session window.
- **Comparison with the author's class:** 101 identical trades on NQ, 57-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** search finished; the final comparison runs are queued.
