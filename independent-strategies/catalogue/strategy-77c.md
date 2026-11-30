# Strategy 77c: the author's open-source classes

Written 2026-11-30 17:37 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

The forward-test table saved on 2026-11-17 has no deployment of this strategy number.

## Classes

### `Strategy77c_B_Enhanced`

*Version:* "Enhanced" build of the author's 2026 forward-test package (v4), deployment B.

A MACD crossover signals a trade when the change in the Forecast Oscillator meets an outer threshold during the selected window. A crossover in the opposite direction can exit the trade when the oscillator change is in the middle band.

- **Entry rule:** At each primary bar close, after CurrentBars[0] reaches FOSCPeriod and the time filter admits the bar, subtract the prior bar’s FOSC(Close, FOSCPeriod) reading from the current reading. The difference must be strictly above NetChangemax or at or below Netchangemin. A cross above the average by the MACD(Close, 12, 26, 9) line over a one-bar lookback submits a long market entry when Direction permits long. A cross below over the same lookback submits a short market entry when Direction permits short.
- **Exits:** Inside the window, a downward cross submits a market exit for an enabled long and an upward cross submits one for an enabled short when the FOSC change is at or above Netchangemin and strictly below NetChangemax. Each side has a non-simulated stop-market order and a profit-target limit order configured with CalculationMode.Percent, SL=1 and TP=3. The values are passed directly as fractions of entry price. With FlattenAtWindowEnd=true, the strategy submits a market exit for an open position at an outside-window bar close and skips signal evaluation. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 also enable the platform’s session-close exit.
- **Filters and limits:** EnableTimeFilter=true, StartTime=90000 and EndTime=113000 use US Central bar times, including the start and excluding the end. If the start is later than the end the window wraps overnight. Disabling the filter admits all bars. Defaults include FOSCPeriod=3, NetChangemax=1, Netchangemin=-1, BarsRequiredToTrade=1 and EntriesPerDirection=1. Direction=TradeDir.Long enables the long branch. TradeDir.Short and TradeDir.Both are available. A change exactly at the lower threshold qualifies for both threshold tests, while one exactly at the upper threshold qualifies for neither.
- **Size:** Quantity=1. Entries and explicit signal or window exits use Quantity. The setting accepts positive whole contracts.
- **Documented set-up:** The July 2026 B deployment uses MNQ 74-minute bars and a 09:00–11:30 US Central window. The roster lists L/S, which selects both directions for this deployment. The delivered source defaults to Direction=TradeDir.Long and says to choose Both for short setups. The separate 70-minute deployment of Strategy 77c has a 07:00–09:15 Central window. On August 16, 2026 the author set the size for both deployments to 10 MNQ. The class default is Quantity=1.
- **Needs:** The class uses NinjaTrader FOSC and MACD on the primary Close series and plots the MACD. It calculates on bar close and adds no data series. It has no tick-series or custom indicator dependency.
- **Limits:** The author says the historical trades used to choose the window may have come from the older session-relative net-change rule. This version uses a bar-to-bar FOSC change. Applying it to another instrument prints a warning and leaves the signal logic active.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-77.md:36-38`, `strategies/strategy-77.md:70-71`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:2-4`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:38-44`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:2-5`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:103-105`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-5`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:23-24`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:73-73`, `content/strategy-descriptions/2026-08-16-wave-4-4-weeks-in-the-intermittent/index.md:2-5`, `content/strategy-descriptions/2026-08-16-wave-4-4-weeks-in-the-intermittent/index.md:117-121`, `content/strategy-descriptions/2026-08-16-wave-4-4-weeks-in-the-intermittent/index.md:129-129`, `data/ocr/c40f6cca7e1789843890478bef42c0a1a619e7751bb36043c735b2d940319f9f.txt:31-32`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy77c_B_Enhanced.cs:11-29`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy77c_B_Enhanced.cs:31-61`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy77c_B_Enhanced.cs:62-91`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy77c_B_Enhanced.cs:94-125`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy77c_B_Enhanced.cs:127-145`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy77c_B_Enhanced.cs:148-192`.

**Files.** [`Strategy77c_B_Enhanced.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy77c_B_Enhanced.cs).

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 forward test), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | MNQ | 74 minute | 2026-07-19 to 2026-07-24 | $0 | — | $0 | 0 | `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 74 | 2019-01-01 to 2026-11-13 | 1 | $395 | 0.35 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): MNQ 74-minute bars; `FOSCPeriod=3`, `NetChangemax=1`, `Netchangemin=-1`, `SL=1`, `TP=3`, `EnableTimeFilter=true`, `StartTime=90000`, `EndTime=113000`, `FlattenAtWindowEnd=true`, `Quantity=10`, `Direction=Both`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSmoothPeriod=9`, `FoscChangeLookback=1`, `MacdCrossLookback=1`.
- **To know before running it:** Documented on MNQ. The source defaults to long only. The L/S roster selection enables both directions for the comparison. The August 16 rebalance specifies Quantity=10 on MNQ for parity. The study pins Quantity=1 on every instrument. The source warns outside MNQ and continues trading. The author could not confirm which net-change implementation generated the historical window selection. At the L/S comparison settings, SL=1 implies a zero long stop and TP=3 implies a negative short target before platform order handling. The earlier NQ 74-minute run logged a non-positive stop price.
- **Comparison with the author's class:** 1 identical trades on NQ, 74-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.

### `Strategy77c_A_Enhanced`

*Version:* "Enhanced" build of the author's 2026 forward-test package (v4), deployment A.

Strategy 77c A trades a MACD crossover when the bar-to-bar change in the Forecast Oscillator reaches either of two extremes. The code defaults to long entries during a morning Central-time window and can also trade short when its direction setting allows it.

- **Entry rule:** Calculate=Calculate.OnBarClose. Once CurrentBars[0] reaches FOSCPeriod=3, an in-window bar close compares the current FOSC(Close,3) with its previous value by subtraction. If the change is strictly greater than NetChangemax=1 or less than or equal to Netchangemin=-1, a cross above of the MACD(12,26,9) line over its average submits a long market entry named Long when long trades are enabled. A cross below under the same threshold condition submits a short market entry named Short when short trades are enabled. Both cross tests look back one bar.
- **Exits:** Inside the window, a downward MACD crossover submits a long market exit, or an upward crossover a short market exit, if that side is enabled and the FOSC change is at or above the lower threshold and strictly below the upper threshold. Each named entry has a stop loss with simulated stops disabled and a profit target. SL=1 and TP=3 pass directly to CalculationMode.Percent, corresponding to 100% and 300% of the entry price. FlattenAtWindowEnd=true submits a market exit on an outside-window bar close if a position is open. The code then returns before testing the oscillator or MACD. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 also enable native session-close handling.
- **Filters and limits:** EnableTimeFilter=true admits bar timestamps at or after StartTime=70000 and strictly before EndTime=91500 on the Central clock. A window whose start exceeds its end wraps across midnight. Turning the filter off also bypasses the window flatten. Direction=TradeDir.Long is the source default, with Short and Both available. EntriesPerDirection=1 and BarsRequiredToTrade=1. The explicit warm-up still waits until CurrentBars[0] reaches FOSCPeriod.
- **Size:** Quantity=1 is the code default. Each entry and market exit uses the configured contract count. The August 16, 2026 rebalance specified ten MNQ contracts per entry for both Strategy 77 deployments.
- **Documented set-up:** The July 2026 roster specifies MNQ on 70-minute bars, 07:00–09:15 US Central, with L/S defined as trading both directions. The source documents the same chart and window and ships with Direction=TradeDir.Long. A separate 74-minute MNQ deployment uses 09:00–11:30 Central. The A class uses FOSCPeriod=3, NetChangemax=1, Netchangemin=-1, SL=1, TP=3 and Quantity=1 by default. On August 16, 2026 the author sized both deployments to ten MNQ contracts.
- **Needs:** Uses the built-in FOSC and MACD on primary closing prices and adds the MACD to the chart. The A build removes the earlier secondary tick series. Its bar-close calculations need only the primary series.
- **Limits:** The source says the historical trades used to select the window may have come from an older session-relative change calculation. This class measures the change in FOSC instead. At exact equality with the upper threshold neither the extreme-entry condition nor the middle-band signal exit is true. At equality with the lower threshold both band tests are true and the MACD crossing direction determines which orders can be submitted. A chart other than MNQ produces an advisory message and still runs the strategy.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2023-12-18-automated-trading-strategy-77-back/index.md:2-4`, `strategies/strategy-77.md:24-30`, `strategies/strategy-77.md:36-38`, `strategies/strategy-77.md:70-71`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:2-4`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:23-24`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:113-115`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-5`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:23-24`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:73-73`, `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174-174`, `content/strategy-descriptions/2026-08-16-wave-4-4-weeks-in-the-intermittent/index.md:117-129`, `data/ocr/c40f6cca7e1789843890478bef42c0a1a619e7751bb36043c735b2d940319f9f.txt:31-32`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy77c_A_Enhanced.cs:11-29`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy77c_A_Enhanced.cs:40-76`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy77c_A_Enhanced.cs:78-101`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy77c_A_Enhanced.cs:103-145`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy77c_A_Enhanced.cs:148-192`.

**Files.** [`Strategy77c_A_Enhanced.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy77c_A_Enhanced.cs).

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 forward test), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | MNQ | 70 minute | 2026-07-19 to 2026-07-24 | $0 | — | $0 | 0 | `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 70 | 2019-01-01 to 2026-11-13 |  |  |  | no_trades |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): MNQ 70-minute bars; `FOSCPeriod=3`, `NetChangemax=1`, `Netchangemin=-1`, `SL=1`, `TP=3`, `EnableTimeFilter=true`, `StartTime=70000`, `EndTime=91500`, `FlattenAtWindowEnd=true`, `Quantity=10`, `Direction=Both`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSignalPeriod=9`, `FoscChangeLookback=1`, `MacdCrossLookback=1`.
- **To know before running it:** Documented on MNQ. The roster defines L/S as both directions. Parity uses Direction=Both, while the source defaults to Long. The August 16 deployment rebalance uses Quantity=10 on MNQ. The one-contract study uses Quantity=1 for each entry. The source says the historical signal version used to select the roster window is unconfirmed. Neither 77 deployment traded in its first four weeks, and the earlier long-only NQ defaults run also showed zero trades. A nonempty parity trade-list comparison remains unverified. FoscChangeLookback must be at most FOSCPeriod. The reference warm-up checks FOSCPeriod before indexing the older FOSC value.
- **State:** identical to the author's class at the reference set-up; the search is running.
